from argparse import Namespace
from contextlib import contextmanager, redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from scripts.evaluate.compare_verifiers import compare
from scripts.evaluate.verifier_cases import archived_sources, load_archived_cases, load_cases, read_suite
from src.verification import verify
from src.core.common import ROOT, DataError, digest, empty_usage, file_hash, read_json, read_jsonl, write_json, write_jsonl
from src.generation.llm_client import LLMError
from src.core.pipeline import Pipeline
from tests.fixtures import CONFIG, QueueClient, chunk, draft, retriever, verdict, verification


class CompareVerifierTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        folder = Path(temporary.name)
        self.args = Namespace(frozen=folder / "frozen", out=folder / "comparison",
                              baseline_ref="fixture", reviews=folder / "review.jsonl",
                              question_id=None, live=False)
        self.args.frozen.mkdir()
        questions, records, scores = [], [], []
        for question_id, text, correct in (
            ("q1", "demo.wait hủy task và ném ngoại lệ ValueError.", False),
            ("q2", "demo.mean trả về giá trị trung bình.", True),
        ):
            response = draft()
            response["claims"][0]["text"] = text
            original = Pipeline(retriever([chunk()]), QueueClient([response]), CONFIG)
            question = question_id + "?"
            b = original.run(question, ["3.11"], "B", question_id)
            # Archived C only establishes the original lineage. Its verdict is not used.
            c = dict(b, mode="C", paired_b_run_id=b["run_id"], run_id=question_id + ".archived")
            questions.append({"question_id": question_id, "question": question})
            records.extend([b, c])
            scores.append({"run_id": b["run_id"], "mode": "B", "question_id": question_id,
                           "system_status": "answer", "review_status": "human_reviewed",
                           "reviewer": "Fixture", "reviewed_at": "TEST_ONLY", "answer_correct": correct,
                           "version_error": False, "citation_links_correct": int(correct),
                           "citation_links_total": 1, "claims_supported": int(correct), "claims_total": 1})
        self.write_snapshot(questions, records)
        write_jsonl(self.args.reviews, scores)

        class Baseline:
            def __getattr__(self, name):
                return getattr(verify, name)

            @staticmethod
            def prompt_version():
                return "fixture-baseline"

            @staticmethod
            def proposition_units(claims):
                return claims, {claim["claim_id"]: claim["claim_id"] for claim in claims}

        @contextmanager
        def baseline(_ref):
            yield Baseline(), {"commit": "fixture", "verifier_prompt": "fixture-baseline"}

        original_loader = patch("scripts.evaluate.compare_verifiers.baseline_verifier", baseline)
        original_loader.start()
        self.addCleanup(original_loader.stop)

    def write_snapshot(self, questions, records):
        frozen = self.args.frozen
        state = {"model_id": "historical-model"}
        write_jsonl(frozen / "questions.jsonl", questions)
        write_json(frozen / "freeze.json", {"state": state, "fingerprint": digest(state), "repeats": 1,
                                           "questions_sha256": file_hash(frozen / "questions.jsonl")})
        write_json(frozen / "RUN_FINISHED.json", {"expected_question_runs": len(questions),
                                                 "completed_question_runs": len(questions)})
        write_jsonl(frozen / "runs.jsonl", [dict(row, repetition=1, freeze_fingerprint=digest(state)) for row in records])

    def test_plan_checks_both_versions_without_calling_model(self):
        self.args.question_id = ["q1"]
        with patch("scripts.evaluate.compare_verifiers.GeminiClient") as client:
            plan = compare(self.args)
            client.assert_not_called()
        self.assertEqual(plan["max_verification_steps_before_transport_retries"], 2)
        self.assertEqual(plan["cases"][0]["planned_units"], {"baseline": 1, "candidate": 2})
        self.assertNotEqual(plan["baseline"]["verifier_prompt"], plan["candidate"]["verifier_prompt"])
        self.assertFalse((self.args.out / "summary.json").exists())

    def test_same_b_and_sources_produce_paired_outcomes_and_reviewed_metrics(self):
        self.args.live = True
        timeout = LLMError("fixture service error", dict(empty_usage(), calls=1, usage_complete=False), code=503)
        client = QueueClient([
            verification(verdict()),
            verification(verdict(cid="c1.p1"), verdict(cid="c1.p2", label="contradicted")),
            timeout,
            verification(verdict()),
        ])
        client.model_id = "comparison-model"
        client.close = Mock()
        before = file_hash(self.args.frozen / "runs.jsonl")
        with patch("scripts.evaluate.compare_verifiers.GeminiClient", return_value=client) as factory, redirect_stdout(StringIO()):
            summary = compare(self.args)
        factory.assert_called_once()
        client.close.assert_called_once()
        self.assertEqual(summary, read_json(self.args.out / "summary.json"))
        self.assertIn("| q1 | 1 | Sai | answer | insufficient_evidence | 1 / 1 |",
                      (self.args.out / "summary.md").read_text(encoding="utf-8"))
        self.assertEqual(file_hash(self.args.frozen / "runs.jsonl"), before)
        for first, second in zip(client.calls[::2], client.calls[1::2]):
            self.assertEqual(first["purpose"], "verify")
            self.assertEqual(second["purpose"], "verify")
            for field in ("question", "requested_versions", "evidence"):
                self.assertEqual(first["payload"][field], second["payload"][field])
        baseline = read_jsonl(self.args.out / "baseline.jsonl")
        candidate = read_jsonl(self.args.out / "candidate.jsonl")
        for old, new in zip(baseline, candidate):
            for key in ("paired_b_run_id", "b_draft_sha256", "draft_claims", "evidence"):
                self.assertEqual(old[key], new[key])
        self.assertEqual(summary["rows"][1]["execution_order"], ["candidate", "baseline"])
        metrics = summary["metrics"]
        self.assertEqual(metrics["candidate"]["verifier_api_errors"], 1)
        self.assertEqual(metrics["candidate"]["correct_refused"]["numerator"], 0)
        self.assertEqual(metrics["candidate"]["incorrect_blocked"]["value"], 1)
        self.assertEqual(metrics["baseline"]["published_b_citation_support"]["value"], 0.5)
        self.assertFalse(metrics["candidate"]["incremental_usage"]["usage_complete"])

    def test_different_archived_evidence_rejected_before_live_run(self):
        self.args.live = True
        path = self.args.frozen / "runs.jsonl"
        records = read_jsonl(path)
        records[1] = dict(records[1], evidence=[dict(records[1]["evidence"][0], text="changed")])
        write_jsonl(path, records)
        with patch("scripts.evaluate.compare_verifiers.GeminiClient") as client, self.assertRaises(DataError):
            compare(self.args)
        client.assert_not_called()
        self.assertFalse(self.args.out.exists())

    def test_sealed_controls_load_in_comparison_and_reject_tampered_source(self):
        case_file = ROOT / "data/benchmarks/verifier_cases_20261130.json"
        self.args.cases, self.args.reviews = case_file, None
        identity, drafts, controls = load_cases(case_file)
        plan = compare(self.args)
        self.assertEqual(plan["snapshot"], identity)
        self.assertEqual(len(drafts), 12)
        self.assertEqual(len({b["run_id"] for b in drafts}), 12)
        self.assertEqual(sum(row["expected_c_status"] == "answer" for row in controls.values()), 6)
        self.assertEqual(plan["max_verification_steps_before_transport_retries"], 24)
        for row in plan["cases"]:
            expected = 1 if row["control"]["group"] == "scope_control" else 2
            self.assertEqual(row["planned_units"], {"baseline": 1, "candidate": expected})
        changed = read_json(case_file)
        changed["sources"][0]["text"] += " Nội dung bị đổi."
        tampered = self.args.out / "tampered.json"
        write_json(tampered, changed)
        with self.assertRaisesRegex(DataError, "Mã băm"):
            load_cases(tampered)

    def test_historical_regressions_use_exact_b_from_archived_pairs(self):
        self.args.cases = ROOT / "data/benchmarks/verifier_regression_cases_20261130.json"
        self.args.reviews = None
        plan = compare(self.args)
        self.assertEqual(plan["input_kind"], "historical_regressions")
        self.assertEqual(plan["max_verification_steps_before_transport_retries"], 14)
        self.assertEqual({row["control"]["historical_c_status"] for row in plan["cases"]},
                         {"answer", "insufficient_evidence"})
        self.assertTrue(all(row["control"]["expected_c_status"] != row["control"]["historical_c_status"]
                            for row in plan["cases"]))
        suite = read_suite(self.args.cases)
        paths = archived_sources(suite)
        rows = read_jsonl(paths["archive_runs"])
        chosen_c = suite["cases"][0]["c_run_id"]
        for row in rows:
            if row["run_id"] == chosen_c:
                row["evidence"] = []
        tampered = self.args.out / "tampered_runs.jsonl"
        write_jsonl(tampered, rows)
        with self.assertRaisesRegex(DataError, "khác bản nháp hoặc nguồn"):
            load_archived_cases(suite, dict(paths, archive_runs=tampered))
