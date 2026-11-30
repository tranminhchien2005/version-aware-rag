import unittest
import json
from unittest.mock import Mock

import numpy as np

from src.common import DataError
from src.generate import evidence_for_prompt
from src.retrieve import question_parts
from tests.fixtures import CONFIG, retriever
from tests.test_api_retrieval import api_chunk


class MultifactRetrievalTests(unittest.TestCase):
    def searcher(self):
        docs = [api_chunk(f"example{i}", "demo.lookup") for i in range(5)]
        docs += [api_chunk("first-fact", "demo.lookup"), api_chunk("second-fact", "demo.lookup")]
        docs += [api_chunk("old-fact", "demo.lookup", "3.10")]
        index = retriever(docs, [[1., 0., 0.]] * 5 + [[0., 1., 0.], [0., 0., 1.], [0., 1., 0.]],
                          dict(CONFIG, retrieval_ranking="api_anchor_context"))
        index.embedder.encode = Mock(side_effect=lambda texts: np.eye(3)[:len(texts)])
        return index

    def test_each_question_part_gets_a_slot_before_whole_query_examples(self):
        index = self.searcher()
        hits = index.search("Python 3.11: demo.lookup yêu cầu thứ nhất là gì và yêu cầu thứ hai là gì?", ["3.11"], "B")
        self.assertEqual([c["chunk_id"] for c in hits[:2]], ["first-fact", "second-fact"])
        self.assertEqual(len(hits), 5)
        self.assertNotIn("old-fact", [c["chunk_id"] for c in hits])
        self.assertEqual(len(index.embedder.encode.call_args.args[0]), 3)

    def test_version_list_and_output_instruction_are_not_question_parts(self):
        q = "So sánh Python 3.10 và 3.11: với demo.lookup, điều kiện đầu tiên là gì và trường hợp còn lại ra sao? Nêu riêng từng phiên bản."
        parts = question_parts(q, ["demo.lookup"])
        self.assertEqual(len(parts), 2)
        self.assertTrue(all("3.10" not in p and "phiên bản" not in p for p in parts))
        self.assertEqual(question_parts("So sánh Python 3.10 và 3.11: demo.lookup hoạt động thế nào?", ["demo.lookup"]), [])

    def test_invalid_part_vector_is_rejected(self):
        index = self.searcher()
        index.embedder.encode = Mock(return_value=np.array([[1., 0., 0.], [0., 1., 0.], [float("nan"), 0., 0.]]))
        with self.assertRaises(DataError):
            index.search("demo.lookup điều kiện đầu là gì và điều kiện sau là gì?", ["3.11"], "B")

    def test_parameter_value_beats_a_higher_scoring_parameter_mention(self):
        index = self.searcher()
        index.chunks[-2]["text"] = "demo.lookup\nIf limit is set to None, the synthetic bound is disabled."
        index.vectors[-2] = [0., 0., -1.]
        hits = index.search("demo.lookup yêu cầu thứ nhất là gì và limit=None hoạt động như thế nào?", ["3.11"], "B")
        self.assertEqual([c["chunk_id"] for c in hits[:2]], ["first-fact", "second-fact"])

    def test_unreviewed_atomic_version_note_does_not_replace_a_behavior_source(self):
        index = self.searcher()
        index.chunks[0]["atomic_version_note"] = True
        index.vectors[0] = [0., 1., 0.]
        hits = index.search("demo.lookup yêu cầu thứ nhất là gì và yêu cầu thứ hai là gì?", ["3.11"], "B")
        self.assertEqual(hits[0]["chunk_id"], "first-fact")

    def test_comparison_interleaves_versions_and_c_retrieves_exactly_as_b(self):
        index = self.searcher()
        question = "So sánh Python 3.10 và 3.11: demo.lookup yêu cầu đầu là gì và yêu cầu sau là gì?"
        b = index.search(question, ["3.10", "3.11"], "B")
        c = index.search(question, ["3.10", "3.11"], "C")
        self.assertEqual(b, c)
        self.assertEqual([item["chunk_id"] for item in b[:2]], ["old-fact", "first-fact"])

    def test_serialized_metadata_still_counts_against_context_budget(self):
        index = self.searcher()
        question = "demo.lookup yêu cầu đầu là gì và yêu cầu sau là gì?"
        first = index.search(question, ["3.11"], "B")[0]
        limit = index.embedder.token_count(json.dumps(evidence_for_prompt([first]), ensure_ascii=False))
        index.config["context_tokens_single"] = limit
        hits = index.search(question, ["3.11"], "B")
        self.assertEqual([c["chunk_id"] for c in hits], ["first-fact"])
        self.assertLessEqual(index.embedder.token_count(json.dumps(evidence_for_prompt(hits), ensure_ascii=False)), limit)

    def test_preceding_fragment_completes_a_list_even_with_repeated_note_prefix(self):
        lead = dict(api_chunk("lead", "demo.lookup"), parent_id="p", parent_start=0, parent_end=20,
                    text="demo.lookup\nVersion note.\nTypes include dicts,")
        end = dict(api_chunk("end", "demo.lookup"), parent_id="p", parent_start=20, parent_end=43,
                   text="demo.lookup\nVersion note.\nlists and tuples apply.")
        # Match exact span lengths, as in the production splitter.
        lead["parent_end"] = len("Types include dicts,")
        end["parent_start"] = lead["parent_end"]
        end["parent_end"] = end["parent_start"] + len("lists and tuples apply.")
        impostor = dict(lead, chunk_id="wrong-parent", parent_id="other")
        docs = [end] + [api_chunk(f"example{i}", "demo.lookup") for i in range(5)] + [lead, impostor]
        index = retriever(docs, config=dict(CONFIG, retrieval_ranking="api_anchor_context"))
        ids = [c["chunk_id"] for c in index.search("demo.lookup", ["3.11"], "B")]
        self.assertIn("lead", ids[:3])
        self.assertNotIn("wrong-parent", ids)


if __name__ == "__main__":
    unittest.main()
