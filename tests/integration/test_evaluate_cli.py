"""Protect evaluation CLI option names without calling an LLM or using real gold."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from argparse import Namespace
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from src.core.common import ROOT, DataError, digest, file_hash, read_json, read_jsonl, write_json, write_jsonl
from scripts.evaluate.cli import freeze, main, report, retrieval_report, run, template
from scripts.evaluate.recheck_verifier import failed_verifications, load_pairs
from src.verification.verify import prompt_version
from src.generation.llm_client import LLMError
from src.core.pipeline import Pipeline
from src.retrieval.query_terms import QUERY_EXPANSION_CONFIG, VI_API_HINTS
from tests.fixtures import CONFIG, QueueClient, chunk, draft, retriever, verdict, verification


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
        result = subprocess.run([sys.executable, "-m", "scripts.evaluate.cli", command, *map(str, options)],
                                cwd=ROOT, capture_output=True, encoding="utf-8", timeout=30)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_review_template_accepts_runs_and_questions_options(self):
        target = self.folder / "review_template.jsonl"
        self.run_cli("review-template", "--runs", self.runs, "--questions", self.questions, "--out", target)
        reviews = read_jsonl(target)
        self.assertEqual([review["mode"] for review in reviews], list("ABC"))
        self.assertTrue(all(review["system_status"] == "clarify" for review in reviews))

    def test_validate_separate_questions_reports_pending_and_checks_sources(self):
        base = read_jsonl(self.questions)[0]
        write_jsonl(self.folder / "data/benchmarks/dev.jsonl", [base])
        write_jsonl(self.folder / "data/corpus/chunks.jsonl", [chunk()])
        pending = dict(base, question_id="pending", question="Thuộc tính gì?", split="test", group_id="external",
                       requested_versions=["3.11"], expected_action="answer", gold_claims=["fixture"],
                       acceptable_evidence_sets=[["d311"]], review_status="codex_source_reviewed")
        reviewed = dict(pending, question_id="reviewed", question="Hành vi thế nào?", review_status="human_reviewed")
        write_jsonl(self.questions, [pending, reviewed])
        options = ["evaluate", "validate", "--split", "test", "--questions", str(self.questions)]
        output = StringIO()
        with patch("scripts.evaluate.cli.ROOT", self.folder), patch("scripts.evaluate.cli.load_environment"):
            with patch.object(sys, "argv", options), redirect_stdout(output):
                main()
            self.assertEqual(json.loads(output.getvalue()), {
                "split": "test", "questions": 2, "human_reviewed": 1, "pending_question_ids": ["pending"],
            })
            with patch.object(sys, "argv", options + ["--require-review"]), self.assertRaisesRegex(DataError, "pending"):
                main()
            write_jsonl(self.questions, [dict(pending, requested_versions=["3.10"]), reviewed])
            with patch.object(sys, "argv", options), self.assertRaisesRegex(DataError, "không áp dụng"):
                main()

    def test_blind_template_round_trips_scores_and_counts_only_rejections(self):
        base = read_jsonl(self.questions)[0]
        questions = [
            dict(base, question_id=f"grading_{i}", question=f"Ca chấm số {i} có thuộc tính gì?",
                 requested_versions=["3.11"], expected_action="answer", gold_claims=["fixture"],
                 acceptable_evidence_sets=[["d311"]])
            for i in range(3)
        ]
        refusal = verification(verdict(), complete=False)
        service_error = LLMError("fixture unavailable", {"calls": 1}, code=503, retryable=True)
        client = QueueClient([reply for outcome in (refusal, refusal, service_error)
                              for reply in (draft(), draft(), outcome)])
        pipeline = Pipeline(retriever(), client, CONFIG)
        records = [record for q in questions
                   for record in pipeline.run_paired(q["question"], q["requested_versions"], q["question_id"])]
        write_jsonl(self.questions, questions)
        write_jsonl(self.runs, records)
        target = self.folder / "blind.jsonl"
        self.run_cli("review-template", "--runs", self.runs, "--questions", self.questions, "--out", target, "--blind")
        reviews = read_jsonl(target)
        self.assertEqual(len(reviews), len(records))
        self.assertTrue(all("mode" not in row for row in reviews))
        self.assertTrue(all(row["requested_versions"] == ["3.11"] for row in reviews))
        self.assertCountEqual([row["run_id"] for row in reviews], [row["run_id"] for row in records])
        marks = {records[1]["run_id"]: True, records[4]["run_id"]: False}
        for row in reviews:
            if row["run_id"] in marks:
                correct = marks[row["run_id"]]
                row.update(review_status="human_reviewed", reviewer="TEST_FIXTURE", reviewed_at="TEST_ONLY",
                           answer_correct=correct, version_error=False, citation_links_correct=int(correct),
                           claims_supported=int(correct))
        write_jsonl(target, reviews)
        metrics = self.folder / "metrics.json"
        self.run_cli("summarize", "--runs", self.runs, "--questions", self.questions, "--reviews", target, "--out", metrics)
        contents = metrics.with_suffix(".md").read_text(encoding="utf-8")
        self.assertIn("Trong **2** lượt B đã trả lời và đã chấm, C chặn đúng **1** và chặn nhầm **1**", contents)
        self.assertIn("| B chưa chấm | 0 | 0 | 1 |", contents)

    def test_retrieval_report_counts_complete_alternative_sets_after_delivery(self):
        base = read_jsonl(self.questions)[0]
        answerable = dict(base, question_id="q2", question="Python 3.11: fixture?",
                          requested_versions=["3.11"], expected_action="answer", gold_claims=["fixture"],
                          acceptable_evidence_sets=[["d1", "d3"], ["d2"]])
        missing = dict(answerable, question_id="q3", question="Python 3.11: missing?",
                         acceptable_evidence_sets=[["d6"]], source_urls=[chunk("d6")["url"]])
        write_jsonl(self.folder / "data/benchmarks/dev.jsonl", [base, answerable, missing])
        target = self.folder / "retrieval.json"
        searcher = retriever([chunk(f"d{i}") for i in range(1, 7)])
        with patch("scripts.evaluate.cli.ROOT", self.folder), patch("src.core.runtime.make_retriever", return_value=searcher):
            retrieval_report(Namespace(split="dev", ranking=None, out=target, profile=True))
        data = read_json(target)
        for mode in "AB":
            self.assertEqual(data["hits_at_delivered_context"][mode]["value"], 0.5)
            self.assertEqual(data["rows"][1]["modes"][mode]["first_complete_rank"], 2)
            self.assertGreater(data["rows"][1]["modes"][mode]["tokens"], 0)
            self.assertGreaterEqual(data["rows"][1]["modes"][mode]["ms"], 0)
            self.assertIsNone(data["rows"][2]["modes"][mode]["first_complete_rank"])
            self.assertEqual(data["rows"][2]["modes"][mode]["first_source_url_rank"], 1)
            self.assertEqual(data["any_source_url_at_delivered_context"][mode]["numerator"], 1)
        self.assertFalse(data["rows"][0]["modes"])

    def test_separate_draft_retrieval_keeps_version_validation_and_reports_config(self):
        base = read_jsonl(self.questions)[0]
        row = dict(base, split="test", question="Python 3.11: fixture?", requested_versions=["3.11"],
                   expected_action="answer", gold_claims=["fixture"], acceptable_evidence_sets=[["d311"]],
                   review_status="codex_source_reviewed")
        write_jsonl(self.questions, [row])
        args = Namespace(split="test", ranking=None, out=self.folder / "retrieval.json", questions=self.questions,
                         allow_draft=False, query_expansion=VI_API_HINTS)
        with patch("src.core.runtime.make_retriever", return_value=retriever()) as create:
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
        with patch("src.core.runtime.make_retriever", return_value=retriever([chunk(f"d{i}") for i in range(1, 7)])):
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
        write_jsonl(data / "benchmarks/dev.jsonl", [row])
        write_jsonl(data / "benchmarks/test.jsonl", [])
        write_jsonl(data / "corpus/chunks.jsonl", [chunk()])
        output = self.folder / "snapshot"
        with patch("scripts.evaluate.cli.ROOT", self.folder), patch("scripts.evaluate.cli.fingerprint", return_value={"model_id": "fixture"}):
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
        write_jsonl(data / "benchmarks/dev.jsonl", read_jsonl(self.questions))
        write_jsonl(data / "benchmarks/test.jsonl", [])
        write_jsonl(data / "corpus/chunks.jsonl", [])
        folder = self.folder / "snapshot"
        state = {"model_id": "fixture-model"}
        with patch("scripts.evaluate.cli.ROOT", self.folder), patch("scripts.evaluate.cli.fingerprint", return_value=state):
            freeze(Namespace(split="dev", out=folder, repeats=2, seed=42))
            with patch.dict(os.environ, {"GEMINI_API_KEY": "unused-fixture"}), patch(
                    "src.core.runtime.make_retriever", return_value=retriever()):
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

    def test_separate_freeze_runs_24_paired_questions_without_network(self):
        base = read_jsonl(self.questions)[0]
        questions = [
            dict(base, question_id=f"synthetic_{number:02}", question=f"Ca giả lập {number} có thuộc tính gì?",
                 split="test", group_id="synthetic_pairs", requested_versions=["3.11"], expected_action="answer",
                 gold_claims=["Nhận định giả lập để kiểm thử luồng chương trình."], acceptable_evidence_sets=[["d311"]])
            for number in range(24)
        ]
        source = self.folder / "separate.jsonl"
        write_jsonl(source, questions)
        original = source.read_text(encoding="utf-8").replace("\n", "\r\n").encode("utf-8-sig")
        source.write_bytes(original)
        write_jsonl(self.folder / "data/benchmarks/dev.jsonl", [base])
        write_jsonl(self.folder / "data/corpus/chunks.jsonl", [chunk()])
        folder = self.folder / "snapshot"
        state = {"model_id": "SYNTHETIC_LLM_TEST_DOUBLE"}
        client = QueueClient([reply for _ in questions for reply in (draft(), draft(), verification(verdict()))])

        def make_fixture_pipeline(retriever_factory, log_path):
            return Pipeline(retriever_factory, client, CONFIG, log_path)

        with (patch("scripts.evaluate.cli.ROOT", self.folder),
              patch("scripts.evaluate.cli.fingerprint", return_value=state),
              patch("scripts.evaluate.cli.load_environment"),
              patch.object(sys, "argv", ["evaluate", "freeze", "--split", "test", "--questions", str(source),
                                         "--out", str(folder), "--seed", "42"])):
            main()
        snapshot = read_json(folder / "freeze.json")
        self.assertEqual(snapshot["source_questions_file"], source.name)
        self.assertEqual(snapshot["questions_sha256"], file_hash(source))
        self.assertEqual((folder / "questions.jsonl").read_bytes(), original)
        self.assertEqual(source.read_bytes(), original)

        with (patch("scripts.evaluate.cli.fingerprint", return_value=state),
              patch.dict(os.environ, {"GEMINI_API_KEY": "unused-fixture"}),
              patch("src.core.common.load_config", return_value=CONFIG),
              patch("src.core.runtime.make_retriever", return_value=retriever()),
              patch("src.core.runtime.make_pipeline", side_effect=make_fixture_pipeline)):
            run(Namespace(frozen=folder))

        runs, frozen = folder / "runs.jsonl", folder / "questions.jsonl"
        records = read_jsonl(runs)
        self.assertEqual(len(records), 72)
        self.assertEqual(len(client.calls), 72)
        self.assertFalse(client.responses)
        pairs = load_pairs(folder, snapshot)
        self.assertEqual(len(pairs), 24)
        for b, c in pairs:
            self.assertEqual((b["status"], c["status"]), ("answer", "answer"))
            self.assertEqual(c["paired_b_run_id"], b["run_id"])
            self.assertEqual(c["b_draft_sha256"], digest({"claims": b["draft_claims"], "evidence": b["evidence"]}))

        reviews, metrics = folder / "reviews.jsonl", folder / "metrics.json"
        template(Namespace(runs=runs, questions=frozen, out=reviews))
        report(Namespace(runs=runs, questions=frozen, reviews=reviews, out=metrics))
        self.assertEqual(len(read_jsonl(reviews)), 72)
        requests = read_json(metrics)["all"]
        self.assertEqual([requests[mode]["requests"] for mode in "ABC"], [24, 24, 24])

    def test_separate_freeze_enforces_review_split_and_dev_test_overlap(self):
        base = read_jsonl(self.questions)[0]
        write_jsonl(self.folder / "data/benchmarks/dev.jsonl", [base])
        write_jsonl(self.folder / "data/corpus/chunks.jsonl", [])
        selected = dict(base, question_id="external", question="Câu kiểm tra riêng?", group_id="external", split="test")
        output = self.folder / "snapshot"
        args = Namespace(split="test", questions=self.questions, out=output, repeats=1, seed=42)
        cases = (
            (dict(selected, review_status="codex_source_reviewed"), "Câu hỏi cần người rà soát"),
            (dict(selected, split="dev"), "Nhãn split"),
            (dict(selected, group_id=base["group_id"]), "Rò rỉ group_id"),
            (dict(selected, question=base["question"]), "Câu gần trùng"),
        )
        with patch("scripts.evaluate.cli.ROOT", self.folder), patch("scripts.evaluate.cli.fingerprint") as state:
            for row, message in cases:
                with self.subTest(message=message):
                    write_jsonl(args.questions, [row])
                    with self.assertRaisesRegex(DataError, message):
                        freeze(args)
                    self.assertFalse(output.exists())
            state.assert_not_called()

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
