import unittest
import unicodedata
from unittest.mock import patch

import numpy as np

from src.retrieval.api_discovery import DefinitionIndex, discovery_terms
from src.retrieval.fact_ranking import FactIndex
from src.retrieval.query_terms import VI_COVERAGE, VI_DISCOVERY, VI_HYBRID_FACTS
from tests.fixtures import CONFIG, retriever
from tests.retrieval.test_fact_ranking import passage


class DiscoveryTests(unittest.TestCase):
    def setUp(self):
        self.question = "Hàm nào tính trung bình điều hòa cho một dãy số?"
        self.docs = [
            passage("older", "sample.other", "Harmonic mean of an iterable.", "3.10"),
            passage("weak", "sample.average", "Arithmetic mean of an iterable."),
            passage("strong", "sample.target", "Harmonic mean of an iterable."),
        ]
        self.config = dict(CONFIG, retrieval_ranking="api_anchor_context",
                           retrieval_query_expansion=VI_DISCOVERY)

    def test_equivalent_spellings_and_weak_queries(self):
        terms = discovery_terms(self.question)
        self.assertIn("harmonic mean", terms)
        self.assertEqual(terms, discovery_terms(unicodedata.normalize("NFD", self.question)))
        self.assertEqual(terms, discovery_terms("Ham nao tinh trung binh dieu hoa cho mot day so?"))
        for q in ("Dùng hàm nào?", "How can I move a file?", "Python 3.11"):
            self.assertEqual(discovery_terms(q), ())

    def test_filter_before_ranking_and_break_ties_by_index(self):
        idx = DefinitionIndex(self.docs, FactIndex(self.docs).sections)
        scores = np.ones(3)
        self.assertEqual(idx.candidates(("harmonic mean",), scores, lambda i: True)[:2], [0, 2])
        self.assertEqual(idx.candidates(("harmonic mean",), scores, lambda i: i != 0, 1), [2])
        self.assertEqual(idx.candidates(("missing",), scores, lambda i: True), [])

    def test_discovery_finds_api_beyond_vector_pool_without_fts(self):
        docs = [passage(str(i), f"sample.item_{i}", "Dummy.") for i in range(24)] + self.docs
        rt = retriever(docs, config=self.config)
        with patch.object(rt.keyword_index, "search", return_value=[]):
            for mode in ("B", "C"):
                rows = rt.search(self.question, ["3.11"], mode)
                self.assertEqual(rows[0]["chunk_id"], "strong")
                self.assertTrue(all(c["source_version"] == "3.11" for c in rows))
                self.assertEqual(len(rows), len({c["chunk_id"] for c in rows}))
            both = rt.search(self.question, ["3.10", "3.11"], "B")
            self.assertEqual([c["chunk_id"] for c in both[:2]], ["older", "strong"])
            with patch.dict(self.config, context_tokens_single=1):
                self.assertFalse(rt.search(self.question, ["3.11"], "B"))

    def test_explicit_queries_and_modules_keep_previous_route(self):
        rt = retriever(self.docs, config=self.config)
        previous = retriever(self.docs, config=dict(self.config, retrieval_query_expansion=VI_HYBRID_FACTS))
        with patch.object(rt.discovery, "candidates", side_effect=AssertionError):
            for question in ("sample.target() tính trung bình điều hòa?", "Trong sample, " + self.question):
                self.assertEqual(rt.search(question, ["3.11"], "B"), previous.search(question, ["3.11"], "B"))

    def test_coverage_prefers_concepts_together_and_keeps_order_on_ties(self):
        idx = DefinitionIndex(self.docs, FactIndex(self.docs).sections)
        self.assertEqual(idx.coverage(("harmonic mean",), [1, 2, 0]), [2, 0])
        self.assertEqual(idx.coverage(("mean",), [0, 1, 2]), [])

    def test_coverage_protects_preferred_last_slot_and_filters_by_version(self):
        docs = [passage(str(i), f"sample.item_{i}", "Harmonic mean.") for i in range(7)]
        docs.append(passage("old", "sample.old", "Harmonic mean.", "3.10"))
        rt = retriever(docs, config=dict(self.config, retrieval_query_expansion=VI_COVERAGE))
        details = {}
        with patch.object(rt.discovery, "coverage", return_value=[6, 4]), \
                patch.object(rt.keyword_index, "search", return_value=[]):
            rows = rt.search(self.question, ["3.11"], "B", diagnostics=details)
        trace = details["api_candidates"][0]
        self.assertEqual(trace["initial"], list("01234"))
        self.assertNotIn("old", trace["pool"])
        self.assertEqual([row["chunk_id"] for row in rows][:5], list("01264"))

    def test_coverage_respects_module_and_explicit_api(self):
        docs = self.docs + [dict(passage("another", "other.mean", "Harmonic mean."), module="other")]
        rt = retriever(docs, config=dict(self.config, retrieval_query_expansion=VI_COVERAGE))
        details = {}
        rt.search("Trong sample, " + self.question, ["3.11"], "B", diagnostics=details)
        self.assertEqual(details["api_candidates"][0]["pool"], ["strong", "weak"])
        with patch.object(rt.discovery, "coverage", side_effect=AssertionError):
            rt.search("sample.target() tính trung bình điều hòa?", ["3.11"], "B")
