"""Retries re-read disk state and never mix a recovered B with an older C."""
import copy
from concurrent.futures import ThreadPoolExecutor
import importlib.util
from pathlib import Path
import subprocess
import sys
import tempfile
from threading import Event
import unittest
from unittest.mock import Mock, patch

from src.core.common import ROOT, DataError, empty_usage, write_jsonl
from src.core.history import load_history
from src.ui.history_actions import retry_options, retry_saved_result
from src.generation.llm_client import LLMError
from src.core.pipeline import Pipeline
from tests.fixtures import CONFIG, QueueClient, draft, retriever, verification, verdict


def busy():
    return LLMError("Temporary service failure", dict(empty_usage(), calls=1, usage_complete=False),
                    code=503, retryable=True)


class RetryFixture:
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.log = Path(temporary.name) / "application.jsonl"
        self.client = QueueClient([])
        self.client.model_id = "saved-model"
        self.client.close = Mock()

    def initial(self, responses):
        self.client.responses.extend(responses)
        return Pipeline(retriever(), self.client, CONFIG, self.log, interaction_id="same-question")

    def factory(self, **kwargs):
        index = Mock(side_effect=AssertionError("A saved retry must not retrieve again"))
        return Pipeline(index, self.client, CONFIG, kwargs["log_path"])

    def entry(self):
        return load_history(self.log)["entries"][0]


class HistoryRetryTests(RetryFixture, unittest.TestCase):
    def test_resume_interrupted_first_c_uses_the_saved_b(self):
        pipeline = self.initial([draft(), verification(verdict())])
        with patch.object(pipeline, "verify_b", side_effect=InterruptedError), self.assertRaises(InterruptedError):
            pipeline.run("q", ["3.11"], "C")
        entry = self.entry()
        self.assertEqual(entry["requested_mode"], "C")
        self.assertTrue(entry["pending_verification"])
        b, = entry["records"]
        self.assertEqual([o["kind"] for o in retry_options(entry)], ["verify"])
        c, = retry_saved_result(self.log, b["run_id"], self.factory)
        self.assertEqual(c["paired_b_run_id"], b["run_id"])
        self.assertEqual([call["purpose"] for call in self.client.calls], ["generate", "verify"])
        self.assertFalse(self.entry()["pending_verification"])

    def test_interrupted_comparison_finishes_c_after_retrying_failed_b(self):
        pipeline = self.initial([draft(), busy(), draft(), verification(verdict())])
        with patch.object(pipeline, "verify_b", side_effect=InterruptedError), self.assertRaises(InterruptedError):
            pipeline.run_paired("q", ["3.11"])
        entry = self.entry()
        self.assertEqual(entry["requested_mode"], "ABC")
        self.assertTrue(retry_options(entry)[0]["verify_after"])
        b, c = retry_saved_result(self.log, entry["records"][1]["run_id"], self.factory)
        self.assertEqual(b["requested_mode"], "ABC")
        self.assertEqual(c["paired_b_run_id"], b["run_id"])
        self.assertFalse(self.entry()["pending_verification"])

    def test_two_sessions_cannot_retry_the_same_failure(self):
        failed = self.initial([busy(), draft()]).run("q", ["3.11"])
        started, finish = Event(), Event()

        def paused_factory(**kwargs):
            started.set()
            self.assertTrue(finish.wait(10))
            return self.factory(**kwargs)

        with ThreadPoolExecutor(max_workers=1) as pool:
            first = pool.submit(retry_saved_result, self.log, failed["run_id"], paused_factory)
            try:
                self.assertTrue(started.wait(10))
                with self.assertRaises(DataError):
                    retry_saved_result(self.log, failed["run_id"], self.factory)
            finally:
                finish.set()
            self.assertEqual(first.result()[0]["status"], "answer")
        self.assertEqual(len(self.client.calls), 2)  # Original failure and one retry.
        self.assertEqual(len(self.entry()["attempts"]), 2)

    def test_retry_lock_is_released_if_process_exits_before_the_call(self):
        failed = self.initial([busy(), draft()]).run("q", ["3.11"])
        script = ("import os, sys\n"
                  "from src.ui.history_actions import claim_retry\n"
                  "with claim_retry(sys.argv[1], sys.argv[2]):\n"
                  "    os._exit(0)\n")
        subprocess.run([sys.executable, "-B", "-c", script, str(self.log), failed["run_id"]],
                       cwd=ROOT, check=True, timeout=15)
        result = retry_saved_result(self.log, failed["run_id"], self.factory)
        self.assertEqual(result[0]["status"], "answer")
        self.assertEqual(len(self.client.calls), 2)

    def test_retry_a_leaves_successful_b_c_unchanged_and_preserves_old_log(self):
        pipeline = self.initial([busy(), draft(), verification(verdict()), draft()])
        original = pipeline.run_paired("q", ["3.11"])
        before = self.log.read_bytes()
        result = retry_saved_result(self.log, original[0]["run_id"], self.factory)
        self.assertEqual(result[0]["status"], "answer")
        self.assertEqual(result[0]["generation_retry_of"], original[0]["run_id"])
        self.assertEqual(self.entry()["records"][1:], original[1:])
        self.assertTrue(self.log.read_bytes().startswith(before))
        self.client.close.assert_called_once()

    def test_retry_b_recovers_its_paired_c_and_counts_failed_generation(self):
        pipeline = self.initial([busy(), draft(), verification(verdict())])
        old_b = pipeline.run("q", ["3.11"])
        old_c = pipeline.verify_b(old_b)
        result = retry_saved_result(self.log, old_b["run_id"], self.factory)
        self.assertEqual([r["status"] for r in result], ["answer", "answer"])
        self.assertEqual(result[1]["paired_b_run_id"], result[0]["run_id"])
        self.assertEqual(result[1]["usage"]["calls"], 3)
        self.assertFalse(result[1]["usage"]["usage_complete"])
        self.assertIn(old_c, self.entry()["attempts"])
        self.assertEqual(self.entry()["records"], result)

    def test_verifier_retry_reuses_exact_b_and_survives_another_failure(self):
        pipeline = self.initial([draft(), busy(), busy(), verification(verdict())])
        b = pipeline.run("q", ["3.11"])
        first_c = pipeline.verify_b(b)
        second_c = retry_saved_result(self.log, first_c["run_id"], self.factory)[0]
        recovered = retry_saved_result(self.log, second_c["run_id"], self.factory)[0]
        self.assertEqual(second_c["status"], "error")
        self.assertEqual(recovered["status"], "answer")
        self.assertEqual(recovered["verification_retry_of"], second_c["run_id"])
        self.assertEqual(recovered["usage"]["calls"], 4)
        self.assertEqual(self.entry()["records"], [b, recovered])
        self.assertEqual([c["purpose"] for c in self.client.calls], ["generate", "verify", "verify", "verify"])

    def test_continue_verification_after_b_was_saved_but_c_was_interrupted(self):
        pipeline = self.initial([busy(), draft(), verification(verdict())])
        old_b = pipeline.run("q", ["3.11"])
        pipeline.verify_b(old_b)
        new_b = pipeline.retry_generation(old_b)
        self.assertTrue(self.entry()["pending_verification"])
        self.assertEqual(retry_options(self.entry())[0]["label"], "Tiếp tục kiểm chứng C")
        result = retry_saved_result(self.log, new_b["run_id"], self.factory)[0]
        self.assertEqual(result["status"], "answer")
        self.assertEqual(self.entry()["records"], [new_b, result])
        self.assertNotIn("verification_retry_of", result)

    def test_stale_or_permanent_failure_is_rejected_before_pipeline_creation(self):
        pipeline = self.initial([busy(), draft()])
        old = pipeline.run("q", ["3.11"])
        retry_saved_result(self.log, old["run_id"], self.factory)
        before = self.log.read_bytes()
        factory = Mock()
        with self.assertRaises(DataError):
            retry_saved_result(self.log, old["run_id"], factory)
        factory.assert_not_called()
        self.assertEqual(self.log.read_bytes(), before)
        permanent = self.initial([LLMError("Unauthorized", code=401)]).run("permanent", ["3.11"])
        with self.assertRaises(DataError):
            retry_saved_result(self.log, permanent["run_id"], factory)
        factory.assert_not_called()

    def test_incomplete_or_mismatched_context_cannot_trigger_service(self):
        failed = self.initial([busy()]).run("q", ["3.11"])
        cases = [{"llm_calls": []}, {"evidence": []}, {"usage": {}}, {"config_version": "changed"},
                 {"prompt_versions": {"generate": "changed"}}, {"draft_claims": None}, {"stage_ms": None}]
        wrong_payload = copy.deepcopy(failed["llm_calls"])
        wrong_payload[0]["payload"]["question"] = "different question"
        cases.append({"llm_calls": wrong_payload})
        out_of_scope = copy.deepcopy(failed)
        out_of_scope.update(question="Python 3.12: q", requested_versions=["3.12"])
        out_of_scope["llm_calls"][0]["payload"].update(question="Python 3.12: q", requested_versions=["3.12"])
        cases.append({key: out_of_scope[key] for key in ("question", "requested_versions", "llm_calls")})
        for changes in cases:
            with self.subTest(changes=list(changes)):
                record = dict(failed, **changes)
                write_jsonl(self.log, [record])
                factory = Mock()
                with self.assertRaises(DataError):
                    retry_saved_result(self.log, failed["run_id"], factory)
                factory.assert_not_called()

    def test_changed_model_or_config_is_blocked_without_new_requests(self):
        for stage in ("generate", "verify"):
            for changed in ("model", "config"):
                with self.subTest(stage=stage, changed=changed):
                    self.log.unlink(missing_ok=True)
                    pipeline = self.initial([busy()] if stage == "generate" else [draft(), busy()])
                    b = pipeline.run("q", ["3.11"])
                    target = pipeline.verify_b(b) if stage == "verify" else b
                    before = self.log.read_bytes()
                    other = QueueClient([])
                    other.model_id = "changed-model" if changed == "model" else "saved-model"
                    config = dict(CONFIG, llm_max_output_tokens=999) if changed == "config" else CONFIG
                    factory = lambda **kwargs: Pipeline(None, other, config, self.log)
                    with self.assertRaisesRegex(DataError, "Model đã đổi|Cấu hình hoặc prompt đã đổi"):
                        retry_saved_result(self.log, target["run_id"], factory)
                    self.assertFalse(other.calls)
                    self.assertEqual(self.log.read_bytes(), before)

    def test_missing_b_or_wrong_draft_prevents_verifier_retry(self):
        pipeline = self.initial([draft(), busy()])
        b = pipeline.run("q", ["3.11"])
        c = pipeline.verify_b(b)
        for records in ([c], [b, dict(c, draft_claims=[])]):
            write_jsonl(self.log, records)
            factory = Mock()
            with self.assertRaises(DataError):
                retry_saved_result(self.log, c["run_id"], factory)
            factory.assert_not_called()

    def test_log_write_failure_stops_before_verification_and_keeps_previous_file(self):
        pipeline = self.initial([busy(), draft()])
        b = pipeline.run("q", ["3.11"])
        pipeline.verify_b(b)
        before = self.log.read_bytes()
        with patch("src.core.pipeline.append_jsonl", side_effect=OSError("disk full")):
            with self.assertRaisesRegex(DataError, "Không lưu được"):
                retry_saved_result(self.log, b["run_id"], self.factory)
        self.assertEqual([c["purpose"] for c in self.client.calls], ["generate", "generate"])
        self.assertEqual(self.log.read_bytes(), before)
        self.client.close.assert_called_once()


@unittest.skipUnless(importlib.util.find_spec("streamlit"), "Streamlit chưa được cài")
class HistoryRetryUiTests(RetryFixture, unittest.TestCase):
    def setUp(self):
        super().setUp()
        log_patch = patch("src.ui.history_ui.APPLICATION_LOG", self.log)
        log_patch.start()
        self.addCleanup(log_patch.stop)

    def app(self):
        from streamlit.testing.v1 import AppTest
        app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=20).run()
        app.sidebar.radio[0].set_value("Lịch sử hỏi đáp").run()
        self.assertFalse(app.exception)
        return app

    def click_retry(self, app, label):
        next(b for b in app.button if b.label == label).click().run()
        self.assertFalse(app.exception)

    def test_b_retry_after_restart_recovers_c_and_persists_without_repeating_on_rerun(self):
        pipeline = self.initial([draft(), busy(), draft(), verification(verdict())])
        original = pipeline.run_paired("saved question", ["3.11"])
        with patch("src.core.runtime.make_pipeline", side_effect=self.factory) as factory:
            app = self.app()
            factory.assert_not_called()
            self.click_retry(app, "Thử lại tạo câu trả lời B")
            self.assertTrue(app.success)
            current = self.entry()["records"]
            self.assertEqual(current[0], original[0])
            self.assertEqual([r["status"] for r in current], ["answer"] * 3)
            self.assertEqual(current[2]["paired_b_run_id"], current[1]["run_id"])
            app.run()
            restarted = self.app()
            self.assertEqual([h.value for h in restarted.subheader][:3], ["Cấu hình " + m for m in "ABC"])
            factory.assert_called_once()

    def test_verifier_failure_can_be_retried_twice_in_history_without_regenerating_b(self):
        pipeline = self.initial([draft(), busy(), busy(), verification(verdict())])
        b = pipeline.run("q", ["3.11"])
        pipeline.verify_b(b)
        with patch("src.core.runtime.make_pipeline", side_effect=self.factory):
            app = self.app()
            self.click_retry(app, "Thử lại kiểm chứng C")
            self.assertTrue(app.warning)
            self.click_retry(app, "Thử lại kiểm chứng C")
            self.assertTrue(app.success)
        self.assertEqual(self.entry()["records"][0], b)
        self.assertEqual(self.entry()["records"][1]["usage"]["calls"], 4)

    def test_model_change_displays_error_and_leaves_the_saved_result_untouched(self):
        failed = self.initial([busy()]).run("q", ["3.11"])
        before = self.log.read_bytes()
        self.client.model_id = "changed-model"
        with patch("src.core.runtime.make_pipeline", side_effect=self.factory):
            app = self.app()
            self.click_retry(app, "Thử lại tạo câu trả lời B")
        self.assertTrue(any("Model đã đổi" in error.value for error in app.error))
        self.assertEqual(self.log.read_bytes(), before)
        self.assertEqual(self.entry()["records"], [failed])
        self.assertEqual(len(self.client.calls), 1)

    def test_incomplete_legacy_record_stays_readable_without_retry_button(self):
        pipeline = self.initial([busy()])
        # Write the legacy fixture once, after removing fields absent in old logs.
        pipeline.log_path = None
        failed = pipeline.run("q", ["3.11"])
        failed.pop("llm_calls")
        write_jsonl(self.log, [failed])
        with patch("src.core.runtime.make_pipeline") as factory:
            app = self.app()
            self.assertIn(failed["answer"], [t.value for t in app.text])
            self.assertFalse(any(button.label.startswith("Thử lại") for button in app.button))
            self.assertTrue(app.info)
            factory.assert_not_called()

    def test_filtered_question_remains_selected_after_retry(self):
        target = self.initial([busy()]).run("target question", ["3.11"])
        self.initial([draft()]).run("unrelated question", ["3.11"])
        self.client.responses.append(draft())
        with patch("src.core.runtime.make_pipeline", side_effect=self.factory):
            app = self.app()
            app.text_input[0].input("target").run()
            self.click_retry(app, "Thử lại tạo câu trả lời B")
        self.assertEqual(app.text_input[0].value, "target")
        self.assertIn("target question", [t.value for t in app.text])
        self.assertNotIn("unrelated question", [t.value for t in app.text])
        recovered = self.entry()["records"][0]
        self.assertEqual(recovered["generation_retry_of"], target["run_id"])

    def test_pending_c_checks_model_before_resuming_verification(self):
        pipeline = self.initial([busy(), draft(), verification(verdict())])
        old_b = pipeline.run("q", ["3.11"])
        pipeline.verify_b(old_b)
        new_b = pipeline.retry_generation(old_b)
        before = self.log.read_bytes()
        self.client.model_id = "changed-model"
        with patch("src.core.runtime.make_pipeline", side_effect=self.factory):
            app = self.app()
            self.click_retry(app, "Tiếp tục kiểm chứng C")
            self.assertTrue(any("Model đã đổi" in error.value for error in app.error))
            self.assertEqual(self.log.read_bytes(), before)
            self.client.model_id = "saved-model"
            self.click_retry(app, "Tiếp tục kiểm chứng C")
            self.assertTrue(app.success)
        self.assertEqual(self.entry()["records"][0], new_b)
        self.assertEqual(self.entry()["records"][1]["status"], "answer")
        self.assertEqual([c["purpose"] for c in self.client.calls], ["generate", "generate", "verify"])
