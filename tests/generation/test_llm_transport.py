"""Transport contract tests use stubs; they do not contact Google or spend tokens."""
import importlib.metadata
import os
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch, call

from src.generation.llm_client import GeminiClient, LLMError, RequestPacer, request_pacer
from tests.fixtures import CONFIG


class ServiceError(Exception):
    def __init__(self, code):
        super().__init__("Synthetic secret should never be echoed")
        self.code = code


def response(text='{"value":1}'):
    return SimpleNamespace(text=text, model_version="stub-model", usage_metadata=SimpleNamespace(
        prompt_token_count=10, candidates_token_count=5, thoughts_token_count=2, total_token_count=17))


def client(responses, attempts=2):
    value = GeminiClient.__new__(GeminiClient)
    value.config = CONFIG
    value.attempts = attempts
    value.min_interval = 5
    value.timeout = 60
    value.total_timeout = 180
    value.pacer = Mock()
    value.model_id = "stub-model"
    value.types = SimpleNamespace(GenerateContentConfig=lambda **kwargs: kwargs, HttpOptions=lambda **kwargs: kwargs)
    value.client = SimpleNamespace(models=SimpleNamespace(generate_content=Mock(side_effect=responses)))
    return value


class TransportTests(unittest.TestCase):
    def setUp(self):
        jitter = patch("src.generation.llm_client.random.uniform", return_value=0)
        jitter.start()
        self.addCleanup(jitter.stop)

    def test_clients_share_the_same_schedule_only_for_the_same_key_and_model(self):
        first = request_pacer("synthetic-key", "model-a")
        self.assertIs(first, request_pacer("synthetic-key", "model-a"))
        self.assertIsNot(first, request_pacer("other-key", "model-a"))
        self.assertIsNot(first, request_pacer("synthetic-key", "model-b"))

    def test_spacing_and_service_backoff_apply_to_every_actual_attempt(self):
        elapsed = [0.0]
        starts = []
        def sleep(seconds):
            elapsed[0] += seconds
        c = client([ServiceError(503), ServiceError(503), ServiceError(503), response()], attempts=4)
        c.pacer = RequestPacer()
        original = c.client.models.generate_content.side_effect
        def generate(**kwargs):
            starts.append(elapsed[0])
            value = next(original)
            if isinstance(value, Exception):
                raise value
            return value
        c.client.models.generate_content.side_effect = generate
        with patch("src.generation.llm_client.time.monotonic", side_effect=lambda: elapsed[0]), patch(
                "src.generation.llm_client.time.sleep", side_effect=sleep):
            reply = c.complete("sys", {}, {}, "generate")
            # Another client sharing the schedule waits after the last attempt.
            c.pacer.wait(5)
        self.assertEqual(starts, [0, 10, 30, 70])
        self.assertEqual(elapsed[0], 75)
        self.assertEqual(reply.usage["calls"], 4)
        self.assertEqual(reply.usage["total_tokens"], 17)
        self.assertFalse(reply.usage["usage_complete"])

    def test_503_spreads_retries_after_server_hint_and_respects_attempt_limit(self):
        error = ServiceError(503)
        error.response = SimpleNamespace(headers={"Retry-After": "24"})
        c = client([error, error, response()], attempts=2)
        with patch("src.generation.llm_client.random.uniform", side_effect=lambda low, high: high):
            with self.assertRaises(LLMError) as caught:
                c.complete("sys", {}, {}, "verify")
        self.assertEqual(c.pacer.defer.call_args_list, [call(30), call(30)])
        self.assertEqual(caught.exception.usage["calls"], 2)
        self.assertEqual(caught.exception.code, 503)

    def test_rate_limit_without_hint_defers_the_next_request_even_after_final_failure(self):
        c = client([ServiceError(429)], attempts=1)
        with self.assertRaises(LLMError) as caught:
            c.complete("sys", {}, {}, "generate")
        c.pacer.defer.assert_called_once_with(60)
        self.assertEqual(caught.exception.usage["calls"], 1)

    def test_long_text_quota_hints_defer_the_pacer_without_a_second_call(self):
        for duration, seconds in (("3h56m46.625772895s", 14206.625772895),
                                  ("1h", 3600), ("7m", 420), ("5m12.5s", 312.5)):
            with self.subTest(duration=duration):
                error = ServiceError(429)
                error.message = f"Please retry in {duration}."
                error.response = SimpleNamespace(headers={"Retry-After": "5"})
                c = client([error, response()])
                with self.assertRaises(LLMError) as caught:
                    c.complete("sys", {}, {}, "generate")
                c.pacer.defer.assert_called_once_with(seconds)
                self.assertEqual(caught.exception.usage["calls"], 1)
                c.client.models.generate_content.assert_called_once()

    def test_successive_calls_use_the_shared_schedule(self):
        elapsed = [0.0]
        pacer = RequestPacer()
        with patch("src.generation.llm_client.time.monotonic", side_effect=lambda: elapsed[0]), patch(
                "src.generation.llm_client.time.sleep", side_effect=lambda seconds: elapsed.__setitem__(0, elapsed[0] + seconds)):
            pacer.wait(5)
            pacer.wait(5)
            pacer.defer(12)
            pacer.wait(5)
        self.assertEqual(elapsed[0], 17)

    def test_invalid_environment_options_raise_data_error(self):
        from src.core.common import DataError
        for option, value in (("LLM_MIN_INTERVAL_SECONDS", "nan"), ("LLM_MIN_INTERVAL_SECONDS", "-1"),
                              ("LLM_MIN_INTERVAL_SECONDS", "bad"), ("LLM_MAX_ATTEMPTS", "two")):
            with self.subTest(option=option, value=value), patch.dict(os.environ, {
                    "GEMINI_API_KEY": "synthetic-key", "LLM_MODEL": "synthetic-model", option: value}):
                with self.assertRaises(DataError):
                    GeminiClient(CONFIG)

    def test_installed_sdk_accepts_client_and_schema_configuration(self):
        try:
            importlib.metadata.version("google-genai")
        except importlib.metadata.PackageNotFoundError:
            self.skipTest("google-genai chưa cài; chưa kiểm thử cấu hình SDK thực tế")
        with patch.dict(os.environ, {"GEMINI_API_KEY": "synthetic-test-key-not-a-real-credential", "LLM_MODEL": "test-model"}):
            from google.genai import types
            from src.generation.generate import SCHEMA
            c = GeminiClient(CONFIG)
            try:
                options = types.GenerateContentConfig(response_mime_type="application/json", response_json_schema=SCHEMA, automatic_continuation=False)
                self.assertEqual(options.response_mime_type, "application/json")
                self.assertEqual(c.model_id, "test-model")
            finally:
                c.close()

    def test_json_usage_and_no_forced_temperature(self):
        c = client([response()])
        reply = c.complete("sys", {"question": "q"}, {}, "generate")
        self.assertEqual(reply.data, {"value": 1})
        self.assertEqual(reply.usage["total_tokens"], 17)
        self.assertEqual(reply.usage["thought_tokens"], 2)
        self.assertNotIn("temperature", c.client.models.generate_content.call_args.kwargs["config"])
        self.assertFalse(c.client.models.generate_content.call_args.kwargs["config"]["automatic_continuation"])

    @patch("src.generation.llm_client.time.sleep")
    def test_rate_limit_retries_are_bounded(self, sleep):
        c = client([ServiceError(429), ServiceError(429)])
        with self.assertRaises(LLMError) as caught:
            c.complete("sys", {}, {}, "generate")
        self.assertEqual(c.client.models.generate_content.call_count, 2)
        self.assertEqual(caught.exception.usage["calls"], 2)
        self.assertFalse(caught.exception.usage["usage_complete"])
        self.assertNotIn("secret", str(caught.exception))
        c.pacer.defer.assert_has_calls([call(60), call(60)])

    @patch("src.generation.llm_client.time.sleep")
    def test_unauthorized_is_not_retried(self, sleep):
        c = client([ServiceError(401)])
        with self.assertRaises(LLMError):
            c.complete("sys", {}, {}, "generate")
        self.assertEqual(c.client.models.generate_content.call_count, 1)
        sleep.assert_not_called()

    @patch("src.generation.llm_client.time.sleep")
    def test_retry_honors_gemini_quota_delay(self, sleep):
        for source in ("structured", "message", "header"):
            with self.subTest(source=source):
                error = ServiceError(429)
                if source == "structured":
                    error.details = {"error": {"details": [{
                        "@type": "type.googleapis.com/google.rpc.RetryInfo", "retryDelay": "4.5s"}]}}
                elif source == "message":
                    error.message = "Please retry in 4.5s."
                else:
                    error.response = SimpleNamespace(headers={"Retry-After": "5"})
                c = client([error, response()])
                reply = c.complete("sys", {}, {}, "verify")
                c.pacer.defer.assert_called_once_with(5 if source == "header" else 4.5)
                self.assertEqual(reply.usage["calls"], 2)
                sleep.reset_mock()

    @patch("src.generation.llm_client.time.sleep")
    def test_long_server_delay_returns_error_without_an_early_retry(self, sleep):
        error = ServiceError(503)
        error.response = SimpleNamespace(headers={"retry-after": "120"})
        c = client([error])
        c.total_timeout = 90
        with self.assertRaises(LLMError) as caught:
            c.complete("sys", {}, {}, "verify")
        sleep.assert_not_called()
        self.assertEqual(caught.exception.usage["calls"], 1)

    def test_queue_deadline_stops_before_an_api_call_and_releases_the_lock(self):
        elapsed = [0.0]
        c = client([response()])
        c.total_timeout = 7
        c.pacer = RequestPacer()
        with patch("src.generation.llm_client.time.monotonic", side_effect=lambda: elapsed[0]), patch(
                "src.generation.llm_client.time.sleep", side_effect=lambda seconds: elapsed.__setitem__(0, elapsed[0] + seconds)):
            c.pacer.defer(30)
            with self.assertRaises(LLMError) as caught:
                c.complete("sys", {}, {}, "verify")
        self.assertEqual(elapsed[0], 7)
        self.assertEqual(caught.exception.usage["calls"], 0)
        self.assertTrue(caught.exception.retryable)
        c.client.models.generate_content.assert_not_called()
        self.assertTrue(c.pacer.lock.acquire(blocking=False))
        c.pacer.lock.release()

    def test_retry_request_timeout_uses_the_remaining_budget(self):
        elapsed = [0.0]
        c = client([response()])
        c.total_timeout = 40
        c.pacer = RequestPacer()
        starts = []
        def generate(**kwargs):
            starts.append(kwargs["config"]["http_options"]["timeout"])
            if len(starts) == 1:
                elapsed[0] += 4
                raise ServiceError(503)
            return response()
        c.client.models.generate_content.side_effect = generate
        with patch("src.generation.llm_client.time.monotonic", side_effect=lambda: elapsed[0]), patch(
                "src.generation.llm_client.time.sleep", side_effect=lambda seconds: elapsed.__setitem__(0, elapsed[0] + seconds)):
            reply = c.complete("sys", {}, {}, "verify")
        self.assertEqual(starts, [40000, 26000])
        self.assertEqual(reply.usage["calls"], 2)

    def test_httpx_connection_error_is_retryable(self):
        from httpx import ConnectError
        c = client([ConnectError("synthetic transport failure"), response()])
        reply = c.complete("sys", {}, {}, "generate")
        self.assertEqual(reply.usage["calls"], 2)
        self.assertFalse(reply.usage["usage_complete"])

    def test_provider_message_is_redacted(self):
        error = ServiceError(404)
        error.message = "Synthetic provider detail with test_secret_provider"
        c = client([error])
        with patch.dict(os.environ, {"GEMINI_API_KEY": "test_secret_provider"}):
            with self.assertRaises(LLMError) as caught:
                c.complete("sys", {}, {}, "generate")
        self.assertIn("Synthetic provider detail", str(caught.exception))
        self.assertNotIn("test_secret_provider", str(caught.exception))

    @patch("src.generation.llm_client.time.sleep")
    def test_retry_then_success_marks_unknown_failed_usage(self, sleep):
        c = client([TimeoutError(), response()])
        reply = c.complete("sys", {}, {}, "generate")
        self.assertEqual(reply.usage["calls"], 2)
        self.assertEqual(reply.usage["total_tokens"], 17)
        self.assertFalse(reply.usage["usage_complete"])

    def test_empty_and_invalid_json_preserve_recorded_usage(self):
        for text in ("", "not json", "[]"):
            with self.subTest(text=text):
                c = client([response(text)])
                with self.assertRaises(LLMError) as caught:
                    c.complete("sys", {}, {}, "generate")
                self.assertEqual(caught.exception.usage["total_tokens"], 17)
                self.assertEqual(c.client.models.generate_content.call_count, 1)


if __name__ == "__main__":
    unittest.main()
