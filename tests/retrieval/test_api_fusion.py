import unittest
from unittest.mock import patch

from src.retrieval.api_candidates import APICandidates
from src.retrieval.query_terms import VI_FUSION
from tests.fixtures import CONFIG, retriever
from tests.retrieval.test_contiguous_retrieval import span
from tests.retrieval.test_fact_ranking import passage


class FusionTests(unittest.TestCase):
    def setUp(self):
        self.config = dict(CONFIG, retrieval_ranking="api_anchor_context", retrieval_query_expansion=VI_FUSION)
        self.docs = [passage(str(i), f"sample.item{i}", "Dummy.") for i in range(7)]
        self.docs.append(passage("older", "sample.target", "Dummy.", "3.10"))
        patcher = patch("src.retrieval.retrieve.SemanticAPI")
        self.semantic = patcher.start().return_value
        self.addCleanup(patcher.stop)
        self.semantic.candidates.side_effect = lambda scores, allowed, limit: [
            i for i in (7, 6, 5) if allowed(i)]

    def test_filter_before_fusion_and_keep_leading_results(self):
        rt = retriever(self.docs, config=self.config)
        for mode in ("B", "C"):
            details = {}
            rows = rt.search("Làm sao vậy?", ["3.11"], mode, diagnostics=details)
            ids = [r["chunk_id"] for r in rows]
            self.assertEqual(ids[:3], ["0", "1", "2"])
            self.assertIn("6", ids[:5])
            self.assertNotIn("older", ids)
            self.assertEqual(len(ids), len(set(ids)))
            self.assertTrue(all("/3.11/" in url for url in details["fusion_urls"][0]))
        self.config["context_tokens_single"] = 1
        self.assertFalse(rt.search("Làm sao vậy?", ["3.11"], "B"))

    def test_ascii_and_named_routes_skip_e5_query(self):
        rt = retriever(self.docs, config=self.config)
        for question in ("Lam sao vay?", "sample.item1() làm gì?", "Trong sample, làm sao vậy?"):
            rt.search(question, ["3.11"], "B")
        self.semantic.scores.assert_not_called()
        rt.search("Làm sao vậy?", ["3.10", "3.11"], "B")
        self.semantic.scores.assert_called_once()

    def test_connected_pair_keeps_both_slots(self):
        docs = self.docs.copy()
        docs[3:5] = [span("a", 0, "Start"), span("b", 5, " here")]
        rt = retriever(docs, config=self.config)
        engine = APICandidates(rt, self.semantic)
        urls = [docs[6]["url"], docs[5]["url"]]
        with patch.object(engine, "rank_scores", return_value={"selective": urls}):
            base, extras, _ = engine.select("Làm sao vậy?", "3.11", [], [], list(range(5)), 5)
        self.assertEqual(base, list(range(5)))
        self.assertEqual(extras, [6, 5])
