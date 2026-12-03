"""Protect evaluation CLI option names without calling an LLM or using real gold."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from argparse import Namespace
from unittest.mock import patch

from src.common import ROOT, DataError, digest, file_hash, read_json, read_jsonl, write_json, write_jsonl
from scripts.evaluate import freeze, report, retrieval_report, run, template
from scripts.recheck_verifier import failed_verifications, load_pairs
from src.verify import prompt_version
from src.pipeline import Pipeline
from src.query_terms import QUERY_EXPANSION_CONFIG, VI_API_HINTS
from tests.fixtures import CONFIG, chunk, retriever


class EvaluationCliTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name)
        question_id = "cli_fixture_not_experimental_data"
        question = {"question_id": question_id, "question": "Hướng dẫn dùng API",
                    "requested_versions": [], "group_id": "cli_fixture", "split": "dev",
                    "expected_action": "clarify", "gold_claims": [], "acceptable_evidence_sets": [],
                    "review_status": "human_reviewed", "reviewer": "TEST_FIXTURE_NOT_A_REAL_REVIEW",
                    "reviewed_at": "TEST_ONLY", "rationale": "Synthetic fixture for CLI option tests."}
        records = Pipeline(None, None, CONFIG).run_paired(question["question"], [], question_id)
        self.runs = self.folder / "runs.jsonl"
        self.questions = self.folder / "questions.jsonl"
        self.reviews = self.folder / "reviews.jsonl"
        write_jsonl(self.runs, records)
        write_jsonl(self.questions, [question])
        write_jsonl(self.reviews, [])

    def run_cli(self, command, *options):
        result = subprocess.run([sys.executable, "-m", "scripts.evaluate", command, *map(str, options)],
                                cwd=ROOT, capture_output=True, encoding="utf-8", timeout=30)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_review_template_accepts_runs_and_questions_options(self):
        target = self.folder / "review_template.jsonl"
        self.run_cli("review-template", "--runs", self.runs, "--questions", self.questions, "--out", target)
        reviews = read_jsonl(target)
        self.assertEqual([review["mode"] for review in reviews], list("ABC"))
        self.assertTrue(all(review["system_status"] == "clarify" for review in reviews))

    def test_retrieval_report_counts_complete_alternative_sets_after_delivery(self):
        base = read_jsonl(self.questions)[0]
        answerable = dict(base, question_id="q2", question="Python 3.11: fixture?",
                          requested_versions=["3.11"], expected_action="answer", gold_claims=["fixture"],
                          acceptable_evidence_sets=[["d1", "d3"], ["d2"]])
        missing = dict(answerable, question_id="q3", question="Python 3.11: missing?",
                       acceptable_evidence_sets=[["d6"]])
        write_jsonl(self.folder / "data/dev.jsonl", [base, answerable, missing])
        target = self.folder / "retrieval.json"
        searcher = retriever([chunk(f"d{i}") for i in range(1, 7)])
        with patch("scripts.evaluate.ROOT", self.folder), patch("src.runtime.make_retriever", return_value=searcher):
            retrieval_report(Namespace(split="dev", ranking=None, out=target))
        data = read_json(target)
        for mode in "AB":
            self.assertEqual(data["hits_at_delivered_context"][mode]["value"], 0.5)
            self.assertEqual(data["rows"][1]["modes"][mode]["first_complete_rank"], 2)
            self.assertIsNone(data["rows"][2]["modes"][mode]["first_complete_rank"])
        self.assertFalse(data["rows"][0]["modes"])

    def test_separate_draft_retrieval_keeps_version_validation_and_reports_config(self):
        base = read_jsonl(self.questions)[0]
        row = dict(base, split="test", question="Python 3.11: fixture?", requested_versions=["3.11"],
                   expected_action="answer", gold_claims=["fixture"], acceptable_evidence_sets=[["d311"]],
                   review_status="codex_source_reviewed")
        write_jsonl(self.questions, [row])
        args = Namespace(split="test", ranking=None, out=self.folder / "retrieval.json", questions=self.questions,
                         allow_draft=False, query_expansion=VI_API_HINTS)
        with patch("src.runtime.make_retriever", return_value=retriever()) as create:
            with self.assertRaisesRegex(DataError, "Câu hỏi cần người rà soát"):
                retrieval_report(args)
            args.allow_draft = True
            retrieval_report(args)
            self.assertEqual(create.call_args.args[0][QUERY_EXPANSION_CONFIG], VI_API_HINTS)
            data = read_json(args.out)
            self.assertEqual(data["review_statuses"], ["codex_source_reviewed"])
            self.assertTrue(data["draft_allowed"])
            self.assertEqual(data["hits_at_delivered_context"]["B"]["value"], 1)
            write_jsonl(self.questions, [dict(row, question="fixture?", requested_versions=["3.10"])])
            with self.assertRaisesRegex(DataError, "không áp dụng"):
                retrieval_report(args)

    def test_clause_order_scores_only_explicit_pairs_in_delivered_context(self):
        base = dict(read_jsonl(self.questions)[0], question="Python 3.11: fixture?", requested_versions=["3.11"],
                    expected_action="answer", gold_claims=["first", "second"])
        pairs = [["d1", "d2"], ["d1", "d4"], ["d4", "d1"], ["d1", "d6"]]
        rows = [dict(base, question_id=str(n), acceptable_evidence_sets=[pair], ordered_evidence_ids=pair)
                for n, pair in enumerate(pairs)]
        rows.append(dict(base, question_id="unannotated", acceptable_evidence_sets=[pairs[0]]))
        write_jsonl(self.questions, rows)
        args = Namespace(split="dev", questions=self.questions, ranking=None, out=self.folder / "order.json")
        with patch("src.runtime.make_retriever", return_value=retriever([chunk(f"d{i}") for i in range(1, 7)])):
            retrieval_report(args)
            data = read_json(args.out)
            self.assertEqual(data["clause_alignment"]["annotated_questions"], 4)
            for mode in "AB":
                self.assertEqual(data["clause_alignment"]["modes"][mode],
                                 dict(ordered=2, reversed=1, incomplete=1, top_two=1))
                self.assertEqual(data["rows"][2]["modes"][mode]["clause_alignment"]["ranks"], [4, 1])
                self.assertNotIn("clause_alignment", data["rows"][4]["modes"][mode])
            write_jsonl(self.questions, [dict(rows[0], ordered_evidence_ids=["d1", "d1"])])
            with self.assertRaisesRegex(DataError, "ordered_evidence_ids"):
                retrieval_report(args)

    def test_summarize_accepts_runs_questions_and_reviews_options(self):
        target = self.folder / "metrics.json"
        self.run_cli("summarize", "--runs", self.runs, "--questions", self.questions,
                     "--reviews", self.reviews, "--out", target)
        metrics = read_json(target)
        self.assertIn("| B chưa chấm | 0 | 0 | 0 |", target.with_suffix(".md").read_text(encoding="utf-8"))
        self.assertEqual(set(metrics), {"all", "cli_fixture"})
        self.assertEqual(metrics["cli_fixture"]["C"]["paired_verification"], metrics["all"]["C"]["paired_verification"])
        for mode in "ABC":
            self.assertEqual(metrics["all"][mode]["requests"], 1)
            self.assertEqual(metrics["all"][mode]["action_accuracy"]["value"], 1)


    def frozen_report(self, repeats=1):
        records = read_jsonl(self.runs)
        state = {"fixture": True}
        for record in records:
            record.update(repetition=1, freeze_fingerprint=digest(state))
        write_jsonl(self.runs, records)
        write_json(self.folder / "freeze.json", {"state": state, "fingerprint": digest(state),
                   "questions_sha256": file_hash(self.questions), "repeats": repeats})
        write_json(self.folder / "RUN_FINISHED.json", {"expected_question_runs": repeats,
                   "completed_question_runs": repeats})
        return Namespace(runs=self.runs, questions=self.questions, reviews=self.reviews,
                         out=self.folder / "metrics.json")

    def test_missing_entire_repetition(self):
        args = self.frozen_report(repeats=2)
        with self.assertRaises(DataError):
            report(args)

    def test_valid_frozen_run(self):
        args = self.frozen_report()
        report(args)
        self.assertEqual(read_json(args.out)["all"]["C"]["requests"], 1)

    def test_changed_question_text_is_rejected_before_scoring(self):
        args = self.frozen_report()
        records = read_jsonl(self.runs)
        for modes in ("A", "B", "C", "ABC"):
            with self.subTest(modes=modes):
                write_jsonl(self.runs, [dict(r, question="Another question") if r["mode"] in modes else r
                                        for r in records])
                with self.assertRaisesRegex(DataError, records[0]["question_id"]):
                    report(args)
                self.assertFalse(args.out.exists())
                self.assertFalse(args.out.with_suffix(".md").exists())

    def test_template_rejects_mismatched_question_in_last_record(self):
        records = read_jsonl(self.runs)
        records[-1]["question"] = "Another question"
        write_jsonl(self.runs, records)
        target = self.folder / "template.jsonl"
        with self.assertRaisesRegex(DataError, records[-1]["question_id"]):
            template(Namespace(runs=self.runs, questions=self.questions, out=target))
        self.assertFalse(target.exists())

    def test_verifier_replay_requires_matching_complete_pairs(self):
        self.frozen_report()
        snapshot = read_json(self.folder / "freeze.json")
        original = read_jsonl(self.runs)
        b, c = load_pairs(self.folder, snapshot)[0]
        self.assertEqual(c["paired_b_run_id"], b["run_id"])
        for invalid in (original[:-1], original + [b], [b, dict(c, paired_b_run_id="other")],
                        [dict(b, question="other"), dict(c, question="other")]):
            with self.subTest(records=len(invalid)):
                write_jsonl(self.runs, invalid)
                with self.assertRaises(DataError):
                    load_pairs(self.folder, snapshot)

    def test_freeze_rejects_wrong_version_before_creating_snapshot(self):
        data = self.folder / "data"
        row = dict(read_jsonl(self.questions)[0], requested_versions=["3.10"],
                   expected_action="answer", gold_claims=["fixture"], acceptable_evidence_sets=[["d311"]])
        write_jsonl(data / "dev.jsonl", [row])
        write_jsonl(data / "test.jsonl", [])
        write_jsonl(data / "chunks.jsonl", [chunk()])
        output = self.folder / "snapshot"
        with patch("scripts.evaluate.ROOT", self.folder), patch("scripts.evaluate.fingerprint", return_value={"model_id": "fixture"}):
            with self.assertRaisesRegex(DataError, row["question_id"]):
                freeze(Namespace(split="dev", out=output, repeats=1, seed=0))
        self.assertFalse(output.exists())

    def test_retry_only_replays_errors_from_verifying_the_same_drafts(self):
        pairs = [({"run_id": key, "status": status}, {}) for key, status in
                 (("verified", "answer"), ("failed", "answer"), ("broken_b", "error"), ("malformed", "answer"))]
        rows = [{"b_run_id": b["run_id"], "c_run_id": "c-" + b["run_id"],
                 "c_status": "answer" if b["run_id"] == "verified" else "error",
                 "error": {"type": "DataError" if b["run_id"] == "malformed" else "LLMError"}}
                for b, _ in pairs]
        previous = {"source_runs_sha256": "h", "verifier_prompt": prompt_version(), "rows": rows}
        retry = failed_verifications(pairs, previous, "h")
        self.assertEqual(retry, [(pairs[1][0], {"run_id": "c-failed", "status": "error"})])
        for changed in (dict(previous, rows=rows[:-1]), dict(previous, source_runs_sha256="other"),
                        dict(previous, verifier_prompt="old")):
            with self.assertRaises(DataError):
                failed_verifications(pairs, changed, "h")

    def test_freeze_to_report_without_network(self):
        # Temporary synthetic gold exercises file contracts, not answer quality.
        data = self.folder / "data"
        write_jsonl(data / "dev.jsonl", read_jsonl(self.questions))
        write_jsonl(data / "test.jsonl", [])
        write_jsonl(data / "chunks.jsonl", [])
        folder = self.folder / "snapshot"
        state = {"model_id": "fixture-model"}
        with patch("scripts.evaluate.ROOT", self.folder), patch("scripts.evaluate.fingerprint", return_value=state):
            freeze(Namespace(split="dev", out=folder, repeats=2, seed=42))
            with patch.dict(os.environ, {"GEMINI_API_KEY": "unused-fixture"}), patch(
                    "src.runtime.make_retriever", return_value=retriever()):
                run(Namespace(frozen=folder))
        args = Namespace(runs=folder / "runs.jsonl", questions=folder / "questions.jsonl",
                         reviews=folder / "reviews.jsonl", out=folder / "metrics.json")
        template(Namespace(runs=args.runs, questions=args.questions, out=args.reviews))
        report(args)
        self.assertEqual(read_json(args.out)["all"]["C"]["requests"], 2)
        self.assertEqual(len(read_jsonl(args.reviews)), 6)
        for row in read_jsonl(args.runs):
            self.assertEqual(row["usage"]["calls"], 0)
            self.assertEqual(row["status"], "clarify")

    def test_changed_gold_after_run(self):
        args = self.frozen_report()
        questions = read_jsonl(self.questions)
        questions[0]["rationale"] += " changed"
        write_jsonl(self.questions, questions)
        with self.assertRaises(DataError):
            report(args)

    def test_detached_frozen_log(self):
        args = self.frozen_report()
        (self.folder / "freeze.json").unlink()
        with self.assertRaises(DataError):
            report(args)

    def test_run_identity_includes_plan(self):
        args = self.frozen_report()
        path = self.folder / "freeze.json"
        snapshot = read_json(path)
        snapshot["snapshot_id"] = digest(snapshot)
        write_json(path, snapshot)
        with self.assertRaises(DataError):
            report(args)
        rows = read_jsonl(self.runs)
        write_jsonl(self.runs, [dict(r, snapshot_id=snapshot["snapshot_id"]) for r in rows])
        report(args)
        write_json(path, dict(snapshot, seed=42))
        with self.assertRaises(DataError):
            report(args)

    def test_finished_marker_required_for_frozen_report(self):
        args = self.frozen_report()
        (self.folder / "RUN_FINISHED.json").unlink()
        with self.assertRaises(DataError):
            report(args)

    def test_c_must_pair_with_b_from_same_repetition(self):
        args = self.frozen_report(repeats=2)
        first = read_jsonl(self.runs)
        second = [dict(row, repetition=2, run_id=row["run_id"] + "_2") for row in first]
        write_jsonl(self.runs, first + second)
        with self.assertRaises(DataError):
            report(args)
        second[2]["paired_b_run_id"] = second[1]["run_id"]
        write_jsonl(self.runs, first + second)
        report(args)
        self.assertEqual(read_json(args.out)["all"]["C"]["requests"], 2)


if __name__ == "__main__":
    unittest.main()
