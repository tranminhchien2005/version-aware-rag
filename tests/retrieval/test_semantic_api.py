import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from src.core.common import DataError
from src.retrieval.fact_ranking import FactIndex
from src.retrieval.query_terms import VI_DISCOVERY, VI_E5, VI_E5_FALLBACK
from src.retrieval.semantic_api import SemanticAPI, build
from tests.fixtures import CONFIG, retriever
from tests.retrieval.test_fact_ranking import passage


class Encoder:
    identity = {"name": "test"}

    def encode(self, texts):
        return np.asarray([[0., 1.] if "Dummy" in t else [1., 0.] for t in texts])


class SemanticAPITests(unittest.TestCase):
    def setUp(self):
        self.docs = [
            passage("old", "sample.target", "Answer.", "3.10"),
            passage("other", "sample.other", "Dummy."),
            passage("new", "sample.target", "Answer."),
        ]
        self.sections = FactIndex(self.docs).sections
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = directory.name
        self.path = build(self.root, self.docs, self.sections, Encoder())

    @patch("src.retrieval.semantic_api.SentenceEmbedder", return_value=Encoder())
    def test_shared_vectors_keep_separate_versions_and_stable_ties(self, _):
        index = SemanticAPI(self.root, self.docs, self.sections)
        self.assertEqual(index.vectors.shape, (2, 2))
        scores = index.scores("Tiếng Việt")
        self.assertEqual(index.candidates(scores, lambda i: True), [0, 2])
        self.assertEqual(index.candidates(scores, lambda i: i != 0, 1), [2])
        self.assertEqual(index.candidates(scores, lambda i: False), [])

    def test_reject_changed_documents_and_invalid_vectors(self):
        np.save(self.path, np.zeros((2, 2)))
        with self.assertRaisesRegex(DataError, "chuẩn hóa"):
            SemanticAPI(self.root, self.docs, self.sections)
        self.docs[0]["text"] += " updated"
        with self.assertRaisesRegex(DataError, "Thiếu chỉ mục"):
            SemanticAPI(self.root, self.docs, self.sections)

    @patch("src.retrieval.retrieve.SemanticAPI")
    def test_unknown_concept_without_lexical_terms_and_explicit_api(self, index):
        model = index.return_value
        model.scores.return_value = np.ones(3)
        model.candidates.return_value = [2]
        rt = retriever(self.docs, config=dict(CONFIG, retrieval_ranking="api_anchor_context",
                                              retrieval_query_expansion=VI_E5))
        rows = rt.search("Hàm nào làm được việc này?", ["3.11"], "B")
        self.assertEqual(rows[0]["chunk_id"], "new")
        self.assertTrue(all(r["source_version"] == "3.11" for r in rows))
        rt.search("sample.target() làm gì?", ["3.11"], "B")
        model.scores.assert_called_once()

    @patch("src.retrieval.retrieve.SemanticAPI")
    def test_fallback_skips_definition_hits_and_named_queries(self, index):
        config = dict(CONFIG, retrieval_ranking="api_anchor_context", retrieval_query_expansion=VI_E5_FALLBACK)
        rt = retriever(self.docs, config=config)
        base = retriever(self.docs, config=dict(config, retrieval_query_expansion=VI_DISCOVERY))
        with patch.object(rt.discovery, "candidates", return_value=[2]), \
                patch.object(base.discovery, "candidates", return_value=[2]):
            for text in ("Hàm nào tính trung bình điều hòa?", "sample.target() làm gì?", "Trong sample, làm gì?"):
                self.assertEqual(rt.search(text, ["3.11"], "B"), base.search(text, ["3.11"], "B"))
        index.return_value.scores.assert_not_called()

    @patch("src.retrieval.retrieve.SemanticAPI")
    def test_fallback_runs_when_definition_and_vector_results_disagree(self, index):
        docs = [passage(str(i), f"sample.item_{i}", "Dummy.") for i in range(8)]
        model = index.return_value
        model.scores.return_value = np.ones(len(docs))
        model.candidates.return_value = [7]
        config = dict(CONFIG, retrieval_ranking="api_anchor_context", retrieval_query_expansion=VI_E5_FALLBACK)
        rt = retriever(docs, config=config)
        text = "Hàm nào tính trung bình điều hòa?"
        with patch.object(rt.discovery, "candidates", return_value=[5, 6]), \
                patch.object(rt.keyword_index, "search", return_value=[]):
            rows = rt.search(text, ["3.11"], "B")
        model.scores.assert_called_once_with(text)
        self.assertEqual([r["chunk_id"] for r in rows][:5], ["5", "6", "0", "1", "7"])

    @patch("src.retrieval.retrieve.SemanticAPI")
    def test_fallback_shares_query_but_filters_each_version(self, index):
        docs = [passage(f"{v}-{i}", f"sample.item_{i}", "Dummy.", v)
                for v in ("3.10", "3.11") for i in range(7)]
        model = index.return_value
        model.scores.return_value = np.ones(len(docs))
        def pick(scores, allowed, limit):
            return [i for i in reversed(range(len(scores))) if allowed(i)][:limit]
        model.candidates.side_effect = pick
        config = dict(CONFIG, retrieval_ranking="api_anchor_context", retrieval_query_expansion=VI_E5_FALLBACK)
        rt = retriever(docs, config=config)
        details = {}
        rows = rt.search("Hàm nào làm được việc này?", ["3.10", "3.11"], "B", diagnostics=details)
        self.assertEqual(details["e5_passes"], ["3.10", "3.11"])
        model.scores.assert_called_once()
        for v in ("3.10", "3.11"):
            ids = [r["chunk_id"] for r in rows if r["source_version"] == v]
            self.assertEqual(ids, [f"{v}-{i}" for i in (0, 1, 2, 3, 6)])
