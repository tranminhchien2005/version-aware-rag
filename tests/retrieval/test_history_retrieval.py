import copy
import json
import unittest

from src.core.common import DataError
from src.generation.generate import evidence_for_prompt
from src.core.pipeline import Pipeline
from tests.fixtures import CONFIG, QueueClient, chunk, draft, retriever, verdict, verification
from tests.retrieval.test_api_retrieval import api_chunk


def note(cid="history", api="demo.compute", targets=None):
    result = chunk(cid, "3.11", history=True)
    result.update(url=result["url"] + "#" + api, text=api + "\nNew in version 3.11.")
    if targets is not None:
        result["history_targets"] = targets
    return result


class HistoryRetrievalTests(unittest.TestCase):
    def index(self, history=None, ranking="api_anchor_context"):
        docs = [api_chunk(f"definition-{i}", "demo.compute", "3.10") for i in range(6)]
        docs += [api_chunk("constant-1", "demo.inf", "3.10"), api_chunk("constant-2", "demo.inf", "3.10")]
        docs += [history or note()]
        return retriever(docs, [[1., 0.]] * 8 + [[0., 1.]], dict(CONFIG, retrieval_ranking=ranking))

    def question(self):
        return "Python 3.10: demo.compute đối số demo.inf cần tính chất gì và trường hợp thứ hai cho kết quả nào?"

    def test_low_scoring_history_survives_multi_part_and_related_constant_competition(self):
        index = self.index()
        for mode in ("B", "C"):
            with self.subTest(mode=mode):
                hits = index.search(self.question(), ["3.10"], mode)
                self.assertEqual(hits[0]["chunk_id"], "history")
                self.assertEqual(len(hits), 5)
                self.assertIn("definition-0", [c["chunk_id"] for c in hits])
                self.assertIn("constant-1", [c["chunk_id"] for c in hits])

    def test_unapproved_ordinary_note_is_not_promoted_or_used_for_the_old_version(self):
        ordinary = api_chunk("ordinary-note", "demo.compute", "3.11")
        ordinary["text"] = "demo.compute\nNew in version 3.11."
        index = self.index(ordinary)
        hits = index.search(self.question(), ["3.10"], "B")
        self.assertNotIn("ordinary-note", [c["chunk_id"] for c in hits])
        self.assertTrue(all(c["evidence_role"] == "ordinary" for c in hits))

    def test_history_targets_remain_a_hard_boundary_before_priority(self):
        index = self.index(note(targets=["3.11"]))
        for mode in ("B", "C"):
            self.assertNotIn("history", [c["chunk_id"] for c in index.search(self.question(), ["3.10"], mode)])

    def test_a_does_not_reserve_history_for_a_version_outside_its_targets(self):
        index = self.index(note(targets=["3.11"]))
        self.assertNotIn("history", [c["chunk_id"] for c in index.search(self.question(), ["3.10"], "A")])

    def test_unrelated_history_does_not_take_the_named_apis_reserved_slot(self):
        index = self.index(note(api="other.unrelated"))
        hits = index.search(self.question(), ["3.10"], "B")
        self.assertEqual(hits[0]["chunk_id"], "definition-0")
        self.assertNotIn("history", [c["chunk_id"] for c in hits])

    def test_multiple_apis_each_get_a_history_slot_without_repeating_every_note(self):
        docs = [api_chunk(f"def-{i}", api, "3.10") for i, api in enumerate(("demo.first", "demo.second"))]
        docs += [note("history-first", "demo.first"), note("history-second", "demo.second"), note("another-first", "demo.first")]
        index = retriever(docs, [[1., 0.]] * 2 + [[0., 1.]] * 3, dict(CONFIG, retrieval_ranking="api_anchor_context"))
        hits = index.search("demo.first và demo.second", ["3.10"], "B")
        self.assertEqual([c["chunk_id"] for c in hits[:2]], ["history-first", "history-second"])
        self.assertEqual(len({c["chunk_id"] for c in hits}), len(hits))

    def test_existing_older_ranking_mode_is_not_changed_by_history_reservation(self):
        index = self.index(ranking="api_anchor")
        self.assertNotIn("history", [c["chunk_id"] for c in index.search(self.question(), ["3.10"], "B")])

    def test_reserved_note_still_obeys_the_serialized_context_budget(self):
        index = self.index()
        item = index.chunks[-1]
        limit = index.embedder.token_count(json.dumps(evidence_for_prompt([item]), ensure_ascii=False))
        index.config["context_tokens_single"] = limit
        hits = index.search(self.question(), ["3.10"], "B")
        self.assertEqual([c["chunk_id"] for c in hits], ["history"])
        self.assertEqual(index.embedder.token_count(json.dumps(evidence_for_prompt(hits), ensure_ascii=False)), limit)

    def test_an_oversized_reserved_note_does_not_hide_later_sources(self):
        large = note()
        large["text"] += " long synthetic detail" * 200
        index = self.index(large)
        index.config["context_tokens_single"] = 100
        hits = index.search(self.question(), ["3.10"], "B")
        self.assertTrue(hits)
        self.assertNotIn("history", [c["chunk_id"] for c in hits])

    def test_history_is_never_published_without_its_review_metadata(self):
        invalid = note()
        invalid["review_status"] = "needs_human_review"
        with self.assertRaises(DataError):
            self.index(invalid)

    def test_c_verifies_the_same_historical_context_and_draft_as_b(self):
        index = self.index()
        client = QueueClient([draft("history", "3.10"), verification(verdict(eid="history"))])
        pipe = Pipeline(index, client, index.config)
        b = pipe.run(self.question(), ["3.10"], "B")
        saved = copy.deepcopy(b)
        c = pipe.verify_b(b)
        self.assertEqual(b, saved)
        self.assertEqual(c["status"], "answer")
        self.assertEqual(c["draft_claims"], b["draft_claims"])
        self.assertEqual(c["evidence"], b["evidence"])
        self.assertEqual(c["verification"][0]["label"], "supported")


if __name__ == "__main__":
    unittest.main()
