import unittest
from types import SimpleNamespace
from unittest.mock import Mock

import numpy as np

from scripts.evaluate.evaluate_api_candidates import DATA, summarize
from src.retrieval.api_candidates import APICandidates, fuse
from src.core.common import read_jsonl
from src.retrieval.query_terms import VI_CONTIGUOUS
from tests.fixtures import CONFIG, retriever
from tests.retrieval.test_fact_ranking import passage


class CandidateTests(unittest.TestCase):
    def test_repeated_url_only_votes_once(self):
        self.assertEqual(fuse([["b", "b", "a"], ["a", "b"]]), ["a", "b"])
        self.assertEqual(fuse([[], ["x", "y"], ["z", "y"]], limit=1), ["y"])
        self.assertEqual(fuse([[], []]), [])

    def test_best_chunk_wins_and_version_is_filtered(self):
        docs = [passage("a", "sample.one", "Dummy."),
                passage("b", "sample.two", "Dummy."),
                passage("c", "sample.one", "Dummy."),
                passage("d", "sample.old", "Dummy.", "3.10")]
        rt = retriever(docs, vectors=np.array([[0., 1.], [.8, .6], [1., 0.], [1., 0.]]),
                       config=dict(CONFIG, retrieval_ranking="api_anchor_context",
                                   retrieval_query_expansion=VI_CONTIGUOUS))
        semantic = SimpleNamespace(scores=Mock(return_value=[]),
                                   candidates=lambda scores, allowed, limit: [i for i in [3, 2, 0, 1] if allowed(i)])
        result = APICandidates(rt, semantic).rank("Làm sao vậy?", "3.11")
        self.assertEqual(result["terms"], [])
        self.assertEqual(result["selective"], result["fusion"])
        ascii_result = APICandidates(rt, semantic).rank("Lam sao vay?", "3.11")
        self.assertEqual(ascii_result["selective"], ascii_result["terms"])
        for method in ("minilm", "e5", "fusion"):
            self.assertEqual(result[method], [docs[0]["url"], docs[1]["url"]])

    def test_recall_cutoffs_include_boundary_and_exclude_missing(self):
        rows = [{"ranks": {"test": i}} for i in (None, 5, 6, 20, 21, 64)]
        self.assertEqual(summarize(rows)["test"], {"5": 1, "20": 3, "64": 5})

    def test_development_labels_are_pending(self):
        rows = read_jsonl(DATA / "questions.jsonl")
        self.assertEqual(len({r["group_id"] for r in rows}), 12)
        self.assertTrue(all(r["split"] == "dev" and r["human_reviewed"] is False for r in rows))
