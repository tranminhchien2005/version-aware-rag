import json
import unittest
from unittest.mock import patch

from src.retrieval.passage_reranker import rerank
from src.retrieval.query_terms import VI_RERANK
from tests.fixtures import CONFIG, retriever
from tests.retrieval.test_contiguous_retrieval import span
from tests.retrieval.test_fact_ranking import passage


def item(name, score, text="Dummy.", version="3.11"):
    return dict(passage(name, "sample.item_" + name, text, version), score=score)


def count(serialized):
    return len(json.loads(serialized))


class PassageRerankerTests(unittest.TestCase):
    def setUp(self):
        self.base = [item(str(i), 0.1 * i) for i in range(5)]

    def test_keep_three_and_replace_only_weaker_passage(self):
        trace = {}
        result = rerank(self.base, [item("new", 0.5)], (), "3.11", 5, count, trace)
        self.assertEqual([c["chunk_id"] for c in result], ["0", "1", "2", "new", "4"])
        self.assertEqual(self.base[3]["chunk_id"], "3")
        self.assertEqual(trace["reranked"][0]["removed"], "3")
        self.assertEqual(rerank(self.base, [item("weak", 0)], (), None, 5, count), self.base)

    def test_preserve_pair_and_skip_repeated_api_and_wrong_version(self):
        pair = [dict(span("a", 0, "x"), score=0), dict(span("b", 1, "y"), score=0)]
        docs = self.base[:3] + pair
        self.assertEqual(rerank(docs, [item("new", 1)], (), "3.11", 5, count), docs)
        offers = [item("0", 1), item("old", 1, version="3.10")]
        self.assertEqual(rerank(docs, offers, (), "3.11", 6, count), docs)

    def test_margin_and_multi_term_guard(self):
        close = item("close", 0.06)
        self.assertEqual(rerank(self.base, [close], (), None, 5, count), self.base)
        docs = self.base[:3] + [item("existing", 0.1, "Files and paths")]
        terms = ("file", "path")
        self.assertEqual(rerank(docs, [item("other", 1, "File")], terms, None, 4, count), docs)
        better = item("better", 1, "File path")
        self.assertEqual(rerank(docs, [better], terms, None, 4, count)[-1], better)

    def test_gain_from_terms_and_fallback_when_first_offer_too_long(self):
        offers = [item("large", 1, "oversized"), item("match", 0.1, "Harmonic means.")]
        def cost(text):
            return 100 if "oversized" in text else count(text)
        result = rerank(self.base, offers, ("harmonic mean",), None, 5, cost)
        self.assertEqual(result[3]["chunk_id"], "match")
        self.assertEqual(rerank(self.base, offers, (), None, 4, cost), self.base)
        self.assertEqual(rerank(self.base, offers, (), None, 6, cost)[:5], self.base)

    @patch("src.retrieval.retrieve.SemanticAPI")
    def test_integration_version_and_budget(self, model):
        docs = [item(str(i), 0) for i in range(7)] + [item("old", 0, version="3.10")]
        config = dict(CONFIG, retrieval_ranking="api_anchor_context", retrieval_query_expansion=VI_RERANK)
        model.return_value.candidates.side_effect = lambda scores, allowed, limit: [
            i for i in (7, 6, 5) if allowed(i)]
        rt = retriever(docs, config=config)
        for mode in ("B", "C"):
            details = {}
            rows = rt.search("Làm sao vậy?", ["3.11"], mode, diagnostics=details)
            self.assertTrue(all(r["source_version"] == "3.11" for r in rows))
            self.assertEqual([r["chunk_id"] for r in rows[:3]], ["0", "1", "2"])
            self.assertEqual(len(details["reranked"]), 1)
        config["context_tokens_single"] = 1
        self.assertFalse(rt.search("Làm sao vậy?", ["3.11"], "B"))
