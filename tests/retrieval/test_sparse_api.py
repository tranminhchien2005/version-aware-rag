import unittest
from unittest.mock import patch

from src.retrieval.api_discovery import DefinitionIndex
from src.retrieval.fact_ranking import FactIndex
from src.retrieval.query_terms import VI_SPARSE
from src.retrieval.sparse_api import SparseAPI, domain_terms
from tests.fixtures import CONFIG, retriever
from tests.retrieval.test_fact_ranking import passage


class SparseTests(unittest.TestCase):
    def test_phrase_boundaries_and_diacritics(self):
        self.assertEqual(domain_terms("mẫu cho thư mục"), ["directory"])
        self.assertEqual(domain_terms("mo-dun cho thu muc"), ["module", "directory"])
        self.assertEqual(domain_terms("mạng và mảng"), ["network", "array"])

    def setUp(self):
        self.docs = [passage(str(i), "sample.item" + str(i), "Read a binary stream from a memory buffer."
                             if i < 2 else "Unrelated text.", "3.10" if not i else "3.11")
                     for i in range(100)]
        self.engine = SparseAPI(DefinitionIndex(self.docs, FactIndex(self.docs).sections), self.docs)
        self.scores = [0.5] * len(self.docs)

    def test_accent_ties_and_filter(self):
        for text in ("Đọc luồng nhị phân trong bộ nhớ", "Doc luong nhi phan trong bo nho"):
            self.assertEqual(self.engine.rank(text, (), self.scores, lambda i: True), [0, 1])
            self.assertEqual(self.engine.rank(text, (), self.scores, lambda i: i != 0), [1])

    def test_generic_or_repeated_terms_are_insufficient(self):
        for text in ("Đọc đọc đọc", "Hàm nào?", "Python"):
            self.assertEqual(self.engine.rank(text, (), self.scores, lambda i: True), [])

    @patch("src.retrieval.retrieve.AccentRestorer")
    def test_named_and_comparison_bypass(self, _):
        rt = retriever(self.docs, config=dict(CONFIG, retrieval_ranking="api_anchor_context",
                                              retrieval_query_expansion=VI_SPARSE))
        with patch.object(rt.sparse, "rank", return_value=[]) as rank:
            rt.search("Hàm sample.item1 đọc gì?", ["3.11"], "B")
            rt.search("Đọc luồng nhị phân bằng cách nào?", ["3.10", "3.11"], "B")
            rank.assert_not_called()
            rt.search("Đọc luồng nhị phân bằng cách nào?", ["3.11"], "B")
            rank.assert_called_once()
