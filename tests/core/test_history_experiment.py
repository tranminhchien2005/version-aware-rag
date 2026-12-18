import copy
import unittest
from unittest.mock import patch

from scripts.evaluate.run_version_differences import append_history, approved_notes, finalize_questions
from scripts.build.prepare_version_differences import prepare
from src.core.common import DataError, read_json, read_jsonl, write_json
from src.core.version_policy import eligible
from tests.fixtures import FakeEmbedder
from tests.integration import test_version_differences as fixtures


class HistoryExperimentTests(unittest.TestCase):
    setUp = fixtures.VersionDifferenceTests.setUp

    def approved(self):
        prepare(self.root, self.out)
        with patch("scripts.evaluate.run_version_differences.APIS", {"math.cbrt"}):
            return approved_notes(self.root, self.out, "2026-11-27T00:00:00Z")

    def test_owner_approval_has_explicit_source_checker_and_no_independent_review_claim(self):
        notes, audit = self.approved()
        self.assertEqual(len(notes), 1)
        self.assertEqual(notes[0]["history_targets"], ["3.10", "3.11"])
        self.assertFalse(notes[0]["independent_human_source_check"])
        self.assertEqual(notes[0]["source_checked_by"], "automated_source_check")
        self.assertTrue(audit[0]["authorization_text"])
        self.assertEqual(read_json(self.root / "data/corpus/history_reviews.json"), [])

    def test_history_append_preserves_every_original_chunk_and_enables_only_the_note(self):
        notes, _ = self.approved()
        original = read_jsonl(self.root / "data/corpus/chunks.jsonl")
        saved = copy.deepcopy(original)
        combined, added = append_history(original, notes, FakeEmbedder())
        self.assertEqual(original, saved)
        self.assertEqual(combined[:len(original)], saved)
        self.assertEqual(len(added), 1)
        self.assertTrue(eligible(added[0], "3.10"))
        self.assertTrue(eligible(added[0], "3.11"))
        ordinary = next(c for c in original if c["text"] == added[0]["text"])
        self.assertFalse(eligible(ordinary, "3.10"))
        self.assertEqual(added[0]["chunk_id"], notes[0]["candidate_id"])

    def test_gold_is_finalized_without_fabricating_human_question_review(self):
        notes, _ = self.approved()
        original = read_jsonl(self.root / "data/corpus/chunks.jsonl")
        combined, added = append_history(original, notes, FakeEmbedder())
        rows = finalize_questions(self.out, {c["chunk_id"]: c for c in combined}, [c["chunk_id"] for c in added], "TEST_ONLY")
        self.assertEqual(len(rows), 6)
        self.assertTrue(all(r["expected_action"] == "answer" for r in rows))
        self.assertTrue(all(not r["human_reviewed"] for r in rows))
        self.assertTrue(all(r["review_status"] == "automated_source_reviewed" for r in rows))

    def test_unapproved_dependency_prevents_finalizing_gold(self):
        self.approved()
        chunks = {c["chunk_id"]: c for c in read_jsonl(self.root / "data/corpus/chunks.jsonl")}
        with self.assertRaisesRegex(DataError, "chưa duyệt"):
            finalize_questions(self.out, chunks, [], "TEST_ONLY")

    def test_modified_approved_note_is_rejected(self):
        self.approved()
        notes = read_json(self.out / "history_reviews.json")
        target = next(h for h in notes if h["event_api"] == "math.cbrt")
        target["text"] += " Unsupported extra assertion."
        write_json(self.out / "history_reviews.json", notes)
        with patch("scripts.evaluate.run_version_differences.APIS", {"math.cbrt"}):
            with self.assertRaisesRegex(DataError, "không khớp candidate"):
                approved_notes(self.root, self.out, "TEST_ONLY")

    def test_appending_the_same_history_id_twice_is_rejected(self):
        notes, _ = self.approved()
        original = read_jsonl(self.root / "data/corpus/chunks.jsonl")
        combined, _ = append_history(original, notes, FakeEmbedder())
        with self.assertRaises(DataError):
            append_history(combined, notes, FakeEmbedder())


if __name__ == "__main__":
    unittest.main()
