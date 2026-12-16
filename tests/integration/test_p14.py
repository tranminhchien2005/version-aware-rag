import unittest
from unittest.mock import patch

from scripts.audit.paths import relocated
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
