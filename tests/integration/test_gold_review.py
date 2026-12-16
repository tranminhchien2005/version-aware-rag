"""Exercise the gold-review handoff with synthetic questions and local sources."""
import unittest
from argparse import Namespace
from pathlib import Path
from tempfile import TemporaryDirectory

from scripts.audit.gold_review import apply, prepare
from src.core.common import DataError, file_hash, read_jsonl, write_json, write_jsonl
from tests.fixtures import chunk


class GoldReviewTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.page = self.root / "page.html"
        self.page.write_text("<p>Fixture</p>", encoding="utf-8")
        self.evidence = dict(chunk(), source_sha256=file_hash(self.page))
        write_jsonl(self.root / "data/corpus/chunks.jsonl", [self.evidence])
        write_json(self.root / "data/corpus/manifest.json", [
            {"source_id": self.evidence["source_id"], "source_version": "3.11",
             "local_path": self.page.name, "sha256": file_hash(self.page)}
        ])
        write_jsonl(self.root / "data/benchmarks/dev.jsonl", [])
        claim = "Nhận định giả lập."
        self.question = {"question_id": "fixture", "question": "Thuộc tính kiểm thử là gì?", "split": "test",
                         "group_id": "example", "requested_versions": ["3.11"], "expected_action": "answer",
                         "gold_claims": [claim], "acceptable_evidence_sets": [["d311"]],
                         "claim_sources": [{"claim": claim, "sources": [
                             {key: self.evidence[key] for key in ("chunk_id", "source_version", "url", "source_sha256")}
                         ]}], "review_status": "codex_source_reviewed", "human_reviewed": False}
        self.questions = self.root / "draft.jsonl"
        write_jsonl(self.questions, [self.question])
        self.package = self.root / "packet"
        prepare(self.root, Namespace(split="test", questions=self.questions, out=self.package))
        self.reviews = self.package / "question_reviews.jsonl"
        self.args = Namespace(split="test", questions=self.questions, reviews=self.reviews, out=self.root / "approved")

    def approved_decision(self):
        return dict(read_jsonl(self.reviews)[0], decision="approve",
                    reviewer="TEST_FIXTURE", reviewed_at="2026-12-11")

    def test_prepares_source_excerpt_and_creates_separate_approved_questions(self):
        preview = (self.package / "REVIEW.md").read_text(encoding="utf-8")
        decision = read_jsonl(self.reviews)[0]
        self.assertIn(self.evidence["url"], preview)
        self.assertIn(self.evidence["text"], preview)
        self.assertIn(decision["review_sha256"], preview)
        self.assertIsNone(decision["decision"])
        write_jsonl(self.reviews, [self.approved_decision()])
        apply(self.root, self.args)
        approved, = read_jsonl(self.args.out / "questions.jsonl")
        self.assertEqual(approved, dict(self.question, review_status="human_reviewed", human_reviewed=True,
                                       reviewer="TEST_FIXTURE", reviewed_at="2026-12-11",
                                       review_sha256=decision["review_sha256"]))
        self.assertEqual(read_jsonl(self.questions), [self.question])
        with self.assertRaises(FileExistsError):
            apply(self.root, self.args)

    def test_apply_rejects_pending_duplicate_and_unsigned_decisions(self):
        pending, = read_jsonl(self.reviews)
        approve = self.approved_decision()
        for rows, error in (([pending], "chờ duyệt"), ([dict(pending, decision="revise")], "cần sửa"),
                            ([approve, approve], "question_id"), ([dict(approve, reviewer=" ")], "thiếu tên")):
            with self.subTest(error=error):
                write_jsonl(self.reviews, rows)
                with self.assertRaisesRegex(DataError, error):
                    apply(self.root, self.args)
                self.assertFalse(self.args.out.exists())

    def test_apply_rejects_changes_to_questions_chunks_and_html(self):
        write_jsonl(self.reviews, [self.approved_decision()])
        write_jsonl(self.questions, [dict(self.question, question="Câu hỏi đã đổi?")])
        with self.assertRaisesRegex(DataError, "đã đổi"):
            apply(self.root, self.args)
        write_jsonl(self.questions, [self.question])
        write_jsonl(self.root / "data/corpus/chunks.jsonl", [dict(self.evidence, text="Changed excerpt.")])
        with self.assertRaisesRegex(DataError, "đã đổi"):
            apply(self.root, self.args)
        self.page.write_text("<p>Changed HTML</p>", encoding="utf-8")
        with self.assertRaisesRegex(DataError, "SHA-256"):
            apply(self.root, self.args)
        self.assertFalse(self.args.out.exists())
