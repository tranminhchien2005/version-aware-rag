import unittest

from src.pairwise_scope import pairwise_coverage, pairwise_examples
from tests.test_api_retrieval import api_chunk


class PairwiseScopeTests(unittest.TestCase):
    def test_explicit_results_and_source_scope(self):
        q = "itertools.pairwise trả về gì với [-4, 7, 9]?"
        docs = [dict(api_chunk("p", "itertools.pairwise"), text="Return successive overlapping pairs.")]
        versions = ["3.11"]
        self.assertEqual(pairwise_examples(q, versions, docs)[0]["python_output"], "[(-4, 7), (7, 9)]")
        self.assertFalse(pairwise_examples(q, ["3.10", "3.11"], docs))
        self.assertFalse(pairwise_examples(q.replace("]?", "] sau khi lọc?"), versions, docs))
        for answer, missing in (("Đầu vào [-4, 7, 9] sinh các cặp kề nhau.", True),
                                ("Các cặp lần lượt là (-4, 9), (7, 9).", True),
                                ("(-4, 7), (7, 9)", False), ("Âm bốn với bảy rồi bảy với chín.", False)):
            claims = [{"text": answer, "applies_to": versions}]
            self.assertEqual(bool(pairwise_coverage(q, versions, claims, docs)), missing)
