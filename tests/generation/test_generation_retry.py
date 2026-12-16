"""Manual generation retries keep the original context and complete cost history."""
import copy
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

from src.core.common import DataError, empty_usage, read_jsonl
from src.generation.llm_client import LLMError
from src.core.pipeline import Pipeline, can_retry_generation
from src.retrieval.query_terms import QUERY_EXPANSION_CONFIG, VI_TECHNICAL_TERMS
from tests.fixtures import CONFIG, QueueClient, draft, retriever, verification, verdict


def busy(calls=1):
    return LLMError("Temporary service failure", dict(empty_usage(), calls=calls, usage_complete=False),
                    code=503, retryable=True)


class GenerationRetryTests(unittest.TestCase):
    def test_repeated_retries_reuse_exact_context_and_preserve_all_attempts(self):
        for mode in "AB":
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as temporary:
                index = retriever()
                index.search = Mock(wraps=index.search)
                client = QueueClient([busy(2), busy(), draft()])
                log = Path(temporary) / "runs.jsonl"
                pipeline = Pipeline(index, client, CONFIG, log)
                first = pipeline.run("question", ["3.11"], mode, question_id="retry-test")
                original = copy.deepcopy(first)
                pipeline._retriever = Mock(side_effect=AssertionError("Must not reload the index"))
                failed_again = pipeline.retry_generation(first)
                recovered = pipeline.retry_generation(failed_again)
                self.assertEqual(first, original)
                index.search.assert_called_once()
                self.assertEqual(recovered["status"], "answer")
                self.assertEqual(recovered["mode"], mode)
                for field in ("question", "question_id", "requested_versions", "corpus_version", "evidence", "retrieved_ids"):
                    self.assertEqual(recovered[field], first[field])
                self.assertEqual(failed_again["generation_retry_of"], first["run_id"])
                self.assertEqual(recovered["generation_retry_of"], failed_again["run_id"])
                self.assertEqual(recovered["generation_attempt"], 3)
                self.assertEqual(recovered["usage"]["calls"], 4)
                self.assertEqual(recovered["incremental_usage"]["calls"], 1)
                self.assertFalse(recovered["usage"]["usage_complete"])
                self.assertEqual(len(recovered["llm_calls"]), 3)
                self.assertTrue(all(c == client.calls[0] for c in client.calls))
                self.assertGreaterEqual(recovered["latency_ms"], failed_again["latency_ms"])
                self.assertEqual([r["run_id"] for r in read_jsonl(log)],
                                 [first["run_id"], failed_again["run_id"], recovered["run_id"]])

    def test_rejects_non_retryable_or_changed_inputs_before_calling_service(self):
        client = QueueClient([busy()])
        pipeline = Pipeline(retriever(), client, CONFIG)
        original = pipeline.run("q", ["3.11"])
        cases = [dict(status="answer"), dict(mode="C"), dict(evidence=[]),
                 dict(error={"type": "LLMError", "retryable": False}),
                 dict(error={"type": "DataError", "retryable": True}),
                 dict(config_version="changed"), dict(prompt_versions={"generate": "changed"})]
        for changes in cases:
            with self.subTest(changes=changes):
                with self.assertRaises(DataError):
                    pipeline.retry_generation(dict(original, **changes))
        self.assertEqual(len(client.calls), 1)

    def test_model_change_requires_a_new_question_run(self):
        old = QueueClient([busy()])
        old.model_id = "old-model"
        previous = Pipeline(retriever(), old, CONFIG).run("q", ["3.11"])
        new = QueueClient([draft()])
        new.model_id = "new-model"
        with self.assertRaisesRegex(DataError, "Model đã đổi"):
            Pipeline(None, new, CONFIG).retry_generation(previous)
        self.assertFalse(new.calls)

    def test_invalid_retry_response_never_publishes_unknown_sources(self):
        client = QueueClient([busy(), draft("unknown")])
        pipeline = Pipeline(retriever(), client, CONFIG)
        recovered = pipeline.retry_generation(pipeline.run("q", ["3.11"]))
        self.assertEqual(recovered["status"], "error")
        self.assertEqual(recovered["claims"], [])
        self.assertEqual(recovered["citations"], [])
        self.assertEqual(recovered["usage"]["calls"], 2)
        self.assertFalse(can_retry_generation(recovered))

    def test_c_uses_recovered_b_and_includes_failed_generation_usage(self):
        pipeline = Pipeline(retriever(), QueueClient([busy(), draft(), verification(verdict())]), CONFIG)
        b = pipeline.retry_generation(pipeline.run("q", ["3.11"]))
        c = pipeline.verify_b(b)
        self.assertEqual(c["status"], "answer")
        self.assertEqual(c["paired_b_run_id"], b["run_id"])
        self.assertEqual(c["draft_claims"], b["draft_claims"])
        self.assertEqual(c["usage"]["calls"], 3)
        self.assertEqual(c["incremental_usage"]["calls"], 1)
        self.assertFalse(c["usage"]["usage_complete"])

    def test_new_query_expansion_keeps_previous_generation_and_verification_retriable(self):
        previous = Pipeline(retriever(), QueueClient([busy()]), CONFIG).run("q", ["3.11"])
        updated = dict(CONFIG, **{QUERY_EXPANSION_CONFIG: VI_TECHNICAL_TERMS})
        pipeline = Pipeline(None, QueueClient([draft(), busy(), verification(verdict())]), updated)
        b = pipeline.retry_generation(previous)
        first_c = pipeline.verify_b(b)
        c = pipeline.verify_b(b, first_c)
        self.assertEqual(c["status"], "answer")
        for result in (b, first_c, c):
            for field in ("config", "config_version", "evidence", "retrieved_ids"):
                self.assertEqual(result[field], previous[field])
        different = Pipeline(None, QueueClient([]), dict(updated, llm_max_output_tokens=102))
        with self.assertRaises(DataError):
            different.retry_generation(previous)
