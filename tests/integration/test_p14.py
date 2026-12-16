import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from scripts.audit.paths import LEGACY_MODULES, archived_path, relocated, verify_archived_files
from scripts.evaluate import run_p14
from scripts.build.prepare_p14 import DRAFT, historical_splits
from src.core.common import DataError, file_hash, read_json, read_jsonl


class HistoricalSplitTests(unittest.TestCase):
    def test_inputs_match_original_audit(self):
        self.assertEqual(len(list(historical_splits())), 27)
        audit = read_json(DRAFT / "audit.json")
        self.assertEqual(file_hash(DRAFT / "questions.jsonl"), audit["questions_sha256"])
        approved = read_jsonl(DRAFT / "approved/questions.jsonl")
        self.assertEqual(len(approved), 48)
        self.assertEqual({q["review_sha256"] for q in approved}, {audit["review_sha256"]})

    def test_changed_input_is_rejected(self):
        with patch("scripts.build.prepare_p14.file_hash", return_value="changed"):
            with self.assertRaises(DataError):
                list(historical_splits())

    def test_missing_input_is_rejected(self):
        with patch("scripts.build.prepare_p14.ROOT", DRAFT / "missing"):
            with self.assertRaises(DataError):
                list(historical_splits())

    def test_archived_paths_and_current_paths_resolve_to_the_same_file(self):
        examples = {
            "data/sources_full.json": "data/sources/sources_full.json",
            "data/corpora/full/data/raw/page.html": "data/corpus/corpora/full/data/sources/raw/page.html",
            "results/frozen/v1/freeze.json": "results/experiments/frozen/v1/freeze.json",
            "results/answer_audits/report.json": "results/audits/answer_audits/report.json",
        }
        for old, current in examples.items():
            self.assertEqual(relocated(old), current)
            self.assertEqual(relocated(current), current)


class ApprovedInputTests(unittest.TestCase):
    def test_frozen_questions_match_the_original_digest(self):
        _, rows = run_p14.read_approved(DRAFT / "approved/questions.jsonl")
        self.assertEqual(len(rows), 48)

    def test_changed_question_with_original_review_hash_is_rejected(self):
        rows = read_jsonl(DRAFT / "approved/questions.jsonl")
        rows[0]["question"] += " changed"
        with TemporaryDirectory() as folder:
            path = Path(folder) / "questions.jsonl"
            path.write_text("\\n".join(json.dumps(row) for row in rows), encoding="utf-8")
            with self.assertRaisesRegex(DataError, "SHA-256"):
                run_p14.read_approved(path)

    def test_reviewer_identity_must_match_approved_content(self):
        draft = read_jsonl(DRAFT / "questions.jsonl")
        reviews = read_jsonl(DRAFT / "review/question_reviews.jsonl")
        reviews[0]["reviewer"] += " changed"
        identity = read_json(DRAFT / "audit.json")["review_sha256"]
        with patch.object(run_p14, "load_review", return_value=(draft, [], {}, {}, identity)), patch.object(
            run_p14, "read_jsonl", return_value=reviews
        ):
            with self.assertRaisesRegex(DataError, "phiếu duyệt"):
                run_p14.verify_inputs()

    def test_check_only_does_not_start_a_run(self):
        with patch.object(run_p14, "verify_inputs", return_value=(b"", [])) as check, patch.object(
            run_p14, "load_environment"
        ) as load, patch.object(run_p14, "make_pipeline") as pipeline:
            run_p14.main(["--check-only"])
            check.assert_called_once()
            load.assert_not_called()
            pipeline.assert_not_called()

    def test_extracted_package_never_uses_parent_git_repository(self):
        with TemporaryDirectory() as folder, patch.object(run_p14.subprocess, "check_output") as git:
            self.assertIsNone(run_p14.git_commit(Path(folder)))
            git.assert_not_called()

    def test_preexisting_results_are_never_overwritten(self):
        with TemporaryDirectory() as folder, patch.object(run_p14, "OUT", Path(folder)):
            with self.assertRaisesRegex(DataError, "check-only"):
                run_p14.main([])


class ArchivedCodeTests(unittest.TestCase):
    def test_all_historical_modules_resolve(self):
        for old in LEGACY_MODULES:
            with self.subTest(old=old):
                self.assertTrue(archived_path(old).is_file())

    def test_relocation_does_not_bypass_hash_check(self):
        old = "src/pipeline.py"
        verify_archived_files({old: file_hash(archived_path(old))})
        with self.assertRaisesRegex(DataError, "SHA-256"):
            verify_archived_files({old: "0" * 64})
