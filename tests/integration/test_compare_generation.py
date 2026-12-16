from argparse import Namespace
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from scripts.evaluate.compare_generation import compare, outcome, validate_case
from src.generation import generate
from src.core.common import DataError, digest, empty_usage, read_jsonl, write_json
from src.generation.llm_client import LLMError
from tests.fixtures import CONFIG, QueueClient, draft
from tests.verification.test_claim_scope import EXAMPLES, source
from tests.generation.test_citation_continuation import HEAD, TAIL, source as continuation_source


class CompareGenerationTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        folder = Path(temporary.name)
        self.args = Namespace(cases=folder / "cases.json", out=folder / "out", question_id=None,
                              baseline_ref="fixture", live=False)
        self.suite = {"format_version": 1, "kind": "frozen_generation_evidence", "config": CONFIG,
                      "corpus_version": "frozen-fixture", "cases": [
                          {"question_id": "scope", "question": "Phạm vi hỗ trợ của demo.parse?",
                           "requested_versions": ["3.11"], "scope_definition_ids": ["d311"],
                           "evidence": [source(), source(EXAMPLES, cid="example")]},
                          {"question_id": "narrow", "question": "demo.parse nhận chuỗi ví dụ không?",
                           "requested_versions": ["3.11"], "scope_definition_ids": [],
                           "evidence": [source(EXAMPLES, cid="example")]},
                      ]}
        write_json(self.args.cases, dict(self.suite, suite_id=digest(self.suite)))
        self.old = "Test-only baseline prompt."
        patcher = patch("scripts.evaluate.compare_generation.baseline_system", return_value=("fixture-commit", self.old))
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_preview_checks_locked_payload_without_connecting(self):
        with patch("scripts.evaluate.compare_generation.GeminiClient") as client:
            plan = compare(self.args)
        client.assert_not_called()
        self.assertEqual(plan["cases"]["scope"]["evidence_ids"], ["d311", "example"])
        self.assertEqual(plan["max_generation_steps_before_transport_retries"], 4)
        self.assertFalse((self.args.out / "summary.json").exists())

    def test_same_payload_schema_and_model_with_distinct_prompts_and_scope_metrics(self):
        example = draft("example")
        example["claims"][0]["text"] = "demo.parse chấp nhận chuỗi ví dụ."
        scope = draft("d311")
        scope["claims"][0]["text"] = "demo.parse hỗ trợ các định dạng ISO 8601 hợp lệ, có ngoại lệ."
        service_error = LLMError("fixture unavailable", dict(empty_usage(), calls=1, usage_complete=False), code=503)
        client = QueueClient([example, scope, example, service_error])
        client.model_id = "fixture-model"
        client.close = Mock()
        self.args.live = True
        with patch("scripts.evaluate.compare_generation.GeminiClient", return_value=client) as factory, redirect_stdout(StringIO()):
            summary = compare(self.args)
        factory.assert_called_once()
        client.close.assert_called_once()
        self.assertEqual([call["system"] for call in client.calls], [self.old, generate.SYSTEM, generate.SYSTEM, self.old])
        for baseline, candidate in zip(read_jsonl(self.args.out / "baseline.jsonl"),
                                       read_jsonl(self.args.out / "candidate.jsonl")):
            for field in ("payload", "schema_sha256", "requested_model_id"):
                self.assertEqual(baseline["llm_calls"][0][field], candidate["llm_calls"][0][field])
            self.assertNotEqual(baseline["prompt_versions"]["generate"], candidate["prompt_versions"]["generate"])
        self.assertEqual(summary["metrics"]["baseline"]["scope_conclusion"], 0)
        self.assertEqual(summary["metrics"]["baseline"]["api_errors"], 1)
        self.assertEqual(summary["metrics"]["candidate"]["scope_conclusion_cites_definition"], 1)
        self.assertEqual(summary["metrics"]["candidate"]["scope_with_exception_marker"], 1)
        self.assertIsNone(summary["rows"][1]["candidate"]["scope_conclusion"])

    def test_tampered_evidence_is_rejected_before_model_initialization(self):
        sealed = dict(self.suite, suite_id=digest(self.suite))
        sealed["cases"][0]["evidence"][0]["text"] = "modified"
        write_json(self.args.cases, sealed)
        self.args.live = True
        with patch("scripts.evaluate.compare_generation.GeminiClient") as client, self.assertRaisesRegex(DataError, "Mã băm"):
            compare(self.args)
        client.assert_not_called()
        self.assertFalse(self.args.out.exists())

    def test_return_description_and_separate_exception_claim_count_as_scope(self):
        record = {"run_id": "fixture", "status": "answer", "error": None, "usage": empty_usage(),
                  "claims": [
                      {"text": "Trả về một datetime tương ứng với chuỗi ngày giờ ở bất kỳ định dạng ISO 8601 hợp lệ nào.",
                       "applies_to": ["3.11"], "evidence_ids": ["definition"]},
                      {"text": "Phạm vi hỗ trợ có các ngoại lệ, gồm giờ và phút phân số.",
                       "applies_to": ["3.11"], "evidence_ids": ["definition", "limits"]},
                  ]}
        result = outcome(record, ["definition"])
        self.assertTrue(result["scope_conclusion_cites_definition"])
        self.assertTrue(result["scope_with_exception_marker"])
        record["claims"][1]["applies_to"] = ["3.10"]
        self.assertFalse(outcome(record, ["definition"])["scope_with_exception_marker"])

    def test_continuation_counts_only_on_the_same_claim_and_version(self):
        group = {"version": "3.11", "evidence_ids": ["head", "tail"]}
        claims = [
            {"text": "Mệnh đề thứ nhất.", "applies_to": ["3.11"], "evidence_ids": ["head"]},
            {"text": "Mệnh đề thứ hai.", "applies_to": ["3.11"], "evidence_ids": ["tail"]},
        ]
        record = {"run_id": "fixture", "status": "answer", "error": None, "usage": empty_usage(), "claims": claims}
        self.assertFalse(outcome(record, [], [group])["continuations_cited"])
        claims[0]["evidence_ids"].append("tail")
        self.assertTrue(outcome(record, [], [group])["continuations_cited"])
        model_claims = [dict(claims[0], evidence_ids=["head"]), claims[1]]
        result = outcome(record, [], [group], model_claims=model_claims)
        self.assertFalse(result["continuations_cited"])
        self.assertTrue(result["continuations_after_completion"])
        claims[0]["applies_to"] = ["3.10"]
        self.assertFalse(outcome(record, [], [group])["continuations_cited"])

    def test_continuation_fixture_requires_adjacent_source(self):
        tail = continuation_source("tail", TAIL, len(HEAD))
        case = {"question_id": "citations", "question": "demo.flag được tính thế nào?",
                "requested_versions": ["3.11"], "evidence": [continuation_source("head", HEAD), tail],
                "continuation_citations": [{"version": "3.11", "evidence_ids": ["head", "tail"]}]}
        validate_case(case)
        tail["parent_id"] = "other"
        with self.assertRaisesRegex(DataError, "không nối liền"):
            validate_case(case)
