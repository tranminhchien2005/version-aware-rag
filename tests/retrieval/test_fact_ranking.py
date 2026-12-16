import unicodedata
import unittest
from unittest.mock import patch

import numpy as np

from src.retrieval.fact_ranking import FactIndex, fact_terms
from src.retrieval.query_terms import VI_HYBRID_FACTS, VI_HYBRID_V2
from tests.fixtures import CONFIG, retriever
from tests.retrieval.test_api_retrieval import api_chunk


def passage(cid, symbol, body, version="3.11"):
    return dict(api_chunk(cid, symbol, version), module="sample", parent_id=symbol,
                text=symbol + "\n" + body)


class FactRankingTests(unittest.TestCase):
    def setUp(self):
        self.docs = [
            passage("other", "sample.other", "A writer object."),
            passage("lead", "sample.read", "Return a reader object."),
            passage("detail", "sample.read", "Use newline for a file."),
            passage("wrong", "sample.old", "A reader object with newline.", "3.10"),
        ]
        self.config = dict(CONFIG, retrieval_ranking="api_anchor_context", retrieval_query_expansion=VI_HYBRID_FACTS)
        self.query = "Trong sample, hàm nào tạo đối tượng đọc? Khi mở tệp cần xử lý xuống dòng thế nào?"

    def test_terms_are_unicode_normalized_and_preserve_identifiers(self):
        text = "Truyền cum_weights cho đối tượng đọc"
        self.assertEqual(fact_terms(text), fact_terms(unicodedata.normalize("NFD", text)))
        self.assertIn("reader object", fact_terms(text))
        self.assertIn("cum_weights", fact_terms(text))

    def test_module_can_recover_missing_candidates_but_respects_filter(self):
        idx = FactIndex(self.docs)
        self.assertEqual(idx.module(self.query), "sample")
        self.assertIsNone(idx.module("Trong unknown, dùng gì?"))
        scores = np.zeros((4, 3))
        scores[3, 1:] = 1
        terms = [("reader object",), ("newline",)]
        self.assertEqual(idx.rerank(self.docs, [0], "sample", terms, scores, lambda i: i != 3), [1, 2])
        self.assertEqual(idx.rerank(self.docs, [], None, terms, scores, lambda i: True), [])

    def test_each_clause_uses_its_own_similarity_column(self):
        idx = FactIndex(self.docs)
        scores = np.zeros((4, 3))
        scores[0, 0] = 1
        scores[1, 1] = scores[2, 2] = 1
        self.assertEqual(idx.rerank(self.docs, [0, 1], None, [(), ()], scores, lambda i: True), [1, 2])

    def test_negated_phrase_does_not_receive_positive_match_bonus(self):
        docs = [passage("negative", "sample.bad", "Non-empty matches are possible."),
                passage("positive", "sample.good", "Empty matches are included.")]
        idx = FactIndex(docs)
        self.assertEqual(idx.rerank(docs, [0, 1], None, [("empty matches",)],
                                    np.zeros((2, 2)), lambda i: True), [1])

    def test_no_fts_still_ranks_and_enforces_budget(self):
        rt = retriever(self.docs, config=self.config)
        with patch.object(rt.keyword_index, "search", return_value=[]):
            for mode in ("B", "C"):
                rows = rt.search(self.query, ["3.11"], mode)
                self.assertEqual([r["chunk_id"] for r in rows[:2]], ["lead", "detail"])
                self.assertTrue(all(r["source_version"] == "3.11" for r in rows))
                self.assertEqual(len(rows), len({r["chunk_id"] for r in rows}))
            with patch.dict(self.config, context_tokens_single=1):
                self.assertEqual(rt.search(self.query, ["3.11"], "B"), [])

    def test_explicit_api_and_single_fact_keep_v2_route(self):
        rt = retriever(self.docs, config=self.config)
        old = retriever(self.docs, config=dict(self.config, retrieval_query_expansion=VI_HYBRID_V2))
        with patch.object(rt.fact_index, "rerank", side_effect=AssertionError):
            for q in ("sample.read() làm gì? Dùng newline thế nào?", "Hàm nào chuẩn hóa chuỗi Unicode?"):
                self.assertEqual(rt.search(q, ["3.11"], "B"), old.search(q, ["3.11"], "B"))

    def test_atomic_notes_are_not_promoted_as_api_definitions(self):
        docs = [dict(self.docs[0], atomic_version_note=True)]
        idx = FactIndex(docs)
        self.assertFalse(idx.sections)
        self.assertIsNone(idx.module(self.query))
