import copy
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from scripts.build.prepare_version_differences import event, historical_scope, locate, prepare, validate
from src.retrieval.chunk import build_chunks
from src.core.common import DataError, file_hash, read_json, read_jsonl, write_json, write_jsonl
from src.retrieval.retrieve import build_index
from tests.fixtures import CONFIG, FakeEmbedder


# Synthetic prose checks dataset contracts; it is never factual evaluation gold.
SPECS = [
    event("random.shuffle", "random", "dev", "synthetic old or new behavior?",
        ["Synthetic old."], ["Synthetic new."], {"3.10": ["Old behavior."], "3.11": ["New behavior."]}),
    event("math.cbrt", "math", "test", "synthetic availability and purpose?",
        ["Synthetic absent."], ["Synthetic present and purpose."],
        {"3.10": [], "3.11": ["New purpose.", "New in version 3.11."]}, added=True),
]


class VersionDifferenceTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.out = self.root / "proposal"
        self.scope = patch("scripts.build.prepare_version_differences.SPECS", SPECS)
        self.scope.start()
        self.addCleanup(self.scope.stop)
        manifest = []
        for version in ("3.10", "3.11"):
            for module in ("random", "math"):
                if module == "random":
                    body = ('<dl class="py function"><dt id="random.shuffle">random.shuffle(x)</dt><dd><p>'
                        + ("Old behavior." if version == "3.10" else "New behavior.") + '</p>'
                        + ('<p><span class="versionmodified">Changed in version 3.11:</span> synthetic change.</p>' if version == "3.11" else '') + '</dd></dl>')
                elif version == "3.10":
                    body = '<p>Synthetic older module; no absence inference allowed.</p>'
                else:
                    body = '<dl class="py function"><dt id="math.cbrt">math.cbrt(x)</dt><dd><p>New purpose.</p><p><span class="versionmodified">New in version 3.11.</span></p></dd></dl>'
                path = self.root / f"data/sources/raw/{module}-{version}.html"
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text('<main><section id="module"><h1>Synthetic fixture</h1>' + body + '</section></main><!--' + version + '-->', encoding="utf-8")
                manifest.append({"source_id": module + version, "source_version": version, "module": module,
                    "final_url": f"https://docs.python.org/{version}/library/{module}.html",
                    "local_path": path.relative_to(self.root).as_posix(), "sha256": file_hash(path)})
        write_json(self.root / "data/corpus/manifest.json", manifest)
        write_json(self.root / "data/corpus/history_reviews.json", [])
        write_jsonl(self.root / "data/benchmarks/dev.jsonl", [])
        write_jsonl(self.root / "data/benchmarks/test.jsonl", [])
        build_chunks(self.root, FakeEmbedder(), CONFIG)
        build_index(self.root, FakeEmbedder())

    def approve(self):
        forms = read_jsonl(self.out / "question_reviews.jsonl")
        for f in forms:
            f.update(decision="approve", source_checked=True, answer_complete=True,
                     version_scope_correct=True, current_action_correct=True, human_reviewed=True,
                     review_status="human_reviewed", reviewer="SYNTHETIC_REVIEW_FIXTURE", reviewed_at="2026-11-27T00:00:00Z")
        write_jsonl(self.out / "question_reviews.jsonl", forms)
        histories = read_json(self.out / "history_reviews.json")
        required = {cid for r in read_jsonl(self.out / "references.jsonl") for cid in r["required_history_candidate_ids"]}
        for h in histories:
            if h["candidate_id"] in required:
                h.update(decision="approve", human_reviewed=True, review_status="human_reviewed",
                         reviewer="SYNTHETIC_REVIEW_FIXTURE", reviewed_at="2026-11-27T00:00:00Z", history_targets=["3.10", "3.11"])
        write_json(self.out / "history_reviews.json", histories)

    def test_current_labels_and_conditional_answers_remain_separate(self):
        before = file_hash(self.root / "data/corpus/history_reviews.json")
        summary = prepare(self.root, self.out)
        self.assertEqual(summary["questions"], 6)
        self.assertEqual(summary["current_actions"], {"answer": 4, "insufficient_evidence": 2})
        self.assertEqual(summary["pending_required_history"], 1)
        self.assertEqual(file_hash(self.root / "data/corpus/history_reviews.json"), before)
        rows = read_jsonl(self.out / "test.jsonl")
        refs = {r["question_id"]: r for r in read_jsonl(self.out / "references.jsonl")}
        active = {r["chunk_id"] for r in read_jsonl(self.root / "data/corpus/chunks.jsonl")}
        for r in rows:
            if r["history_dependent"]:
                self.assertEqual(r["gold_claims"], [])
                self.assertEqual(r["acceptable_evidence_sets"], [])
                ref = refs[r["question_id"]]
                self.assertTrue(ref["reference_claims"])
                self.assertTrue(ref["required_history_candidate_ids"])
                self.assertTrue(set(ref["required_history_candidate_ids"]).isdisjoint(active))

    def test_unreviewed_draft_cannot_pass_the_review_gate(self):
        prepare(self.root, self.out)
        with self.assertRaisesRegex(DataError, "chờ người duyệt"):
            validate(self.root, self.out, require_review=True)

    def test_scoped_required_approval_does_not_require_optional_notes_or_promote_them(self):
        prepare(self.root, self.out)
        self.approve()
        summary = validate(self.root, self.out, require_review=True)
        self.assertEqual(summary["pending_required_history"], 0)
        self.assertEqual(summary["pending_history"], 1)
        self.assertEqual(summary["history_promoted"], 0)
        self.assertEqual(read_json(self.root / "data/corpus/history_reviews.json"), [])

    def test_approval_word_without_actual_checks_does_not_pass(self):
        prepare(self.root, self.out)
        self.approve()
        forms = read_jsonl(self.out / "question_reviews.jsonl")
        forms[0]["source_checked"] = None
        write_jsonl(self.out / "question_reviews.jsonl", forms)
        with self.assertRaisesRegex(DataError, "thiếu kết quả"):
            validate(self.root, self.out, require_review=True)

    def test_review_edits_cannot_change_the_underlying_question_or_history_text(self):
        prepare(self.root, self.out)
        forms = read_jsonl(self.out / "question_reviews.jsonl")
        original = copy.deepcopy(forms)
        forms[0]["question"] += " Modified."
        write_jsonl(self.out / "question_reviews.jsonl", forms)
        with self.assertRaisesRegex(DataError, "Nội dung câu hỏi"):
            validate(self.root, self.out)
        write_jsonl(self.out / "question_reviews.jsonl", original)
        histories = read_json(self.out / "history_reviews.json")
        histories[0]["text"] += " Unsupported extra claim."
        write_json(self.out / "history_reviews.json", histories)
        with self.assertRaisesRegex(DataError, "candidate đã bị sửa"):
            validate(self.root, self.out)

    def test_prepare_never_overwrites_a_review_in_progress(self):
        prepare(self.root, self.out)
        forms = read_jsonl(self.out / "question_reviews.jsonl")
        forms[0]["corrections"] = "Review in progress."
        write_jsonl(self.out / "question_reviews.jsonl", forms)
        before = file_hash(self.out / "question_reviews.jsonl")
        with self.assertRaises(DataError):
            prepare(self.root, self.out)
        self.assertEqual(file_hash(self.out / "question_reviews.jsonl"), before)

    def test_immutable_dataset_or_changed_corpus_invalidates_the_proposal(self):
        prepare(self.root, self.out)
        path = self.out / "dev.jsonl"
        original = path.read_bytes()
        path.write_text('{}\n', encoding="utf-8")
        with self.assertRaisesRegex(DataError, "Bộ đề"):
            validate(self.root, self.out)
        path.write_bytes(original)
        write_json(self.root / "data/corpus/history_reviews.json", [{"synthetic": "changed corpus"}])
        with self.assertRaisesRegex(DataError, "Snapshot"):
            validate(self.root, self.out)

    def test_whole_family_cannot_leak_between_dev_and_test(self):
        altered = copy.deepcopy(SPECS)
        altered[1]["family"] = "random"
        with patch("scripts.build.prepare_version_differences.SPECS", altered):
            with self.assertRaisesRegex(DataError, "Rò rỉ group_id"):
                prepare(self.root, self.out)
        self.assertFalse(self.out.exists())

    def test_selected_new_note_does_not_authorize_a_purpose_claim(self):
        scope = historical_scope(SPECS[1])
        self.assertNotIn("purpose", " ".join(scope["3.11"]))
        self.assertNotIn("Synthetic present", " ".join(scope["3.11"]))

    def test_fragment_selection_requires_contiguous_unchanged_source_text(self):
        parent = {"parent_id": "p", "url": "https://docs.python.org/3.11/", "text": "abcd efgh"}
        with self.assertRaises(DataError):
            locate(parent, "absent", [])
        fragments = [{"parent_id": "p", "parent_start": 0, "parent_end": 3, "chunk_id": "one", "text": "prefix\nabc"},
                     {"parent_id": "p", "parent_start": 5, "parent_end": 9, "chunk_id": "two", "text": "prefix\nefgh"}]
        with self.assertRaises(DataError):
            locate(parent, "abcd efgh", fragments)


if __name__ == "__main__":
    unittest.main()
