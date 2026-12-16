import unittest
from unittest.mock import Mock, patch

import torch

from src.core.common import DataError
from src.retrieval.cross_encoder import LocalCrossEncoder
from src.retrieval.passage_reranker import rerank
from src.retrieval.query_terms import VI_CROSS
from tests.fixtures import CONFIG, retriever
from tests.retrieval.test_passage_reranker import item, count


class CrossEncoderTests(unittest.TestCase):
    def test_scores_and_checks_tensor_dimensions(self):
        scorer = LocalCrossEncoder.__new__(LocalCrossEncoder)
        scorer.tokenizer = Mock(return_value={"input_ids": torch.zeros((2, 8))})
        scorer.model = Mock()
        docs = [item("a", 0), item("b", 0)]
        scorer.model.return_value.logits = torch.tensor([[1.], [-2.]])
        self.assertEqual(scorer.score("question", docs), {"a": 1., "b": -2.})
        for logits in (torch.zeros((2, 2)), torch.tensor([[float("nan")], [0.]])):
            scorer.model.return_value.logits = logits
            with self.assertRaises(DataError):
                scorer.score("question", docs)
        scorer.tokenizer.return_value = {"input_ids": torch.zeros((2, 513))}
        with self.assertRaises(DataError):
            scorer.score("question", docs)

    def test_margin_and_scope(self):
        docs = [item(str(i), 0.) for i in range(4)]
        candidates = [item("new", 0.), item("other", 1., version="3.10")]
        scorer = Mock(return_value={"3": 1., "new": 1.5})
        args = (docs, candidates, (), "3.11", 4, count)
        self.assertEqual(rerank(*args, pair_score=scorer), docs)
        scorer.assert_called_once_with([docs[-1], candidates[0]])
        scorer.return_value["new"] = 1.51
        self.assertEqual(rerank(*args, pair_score=scorer), docs[:3] + candidates[:1])

    @patch("src.retrieval.retrieve.LocalCrossEncoder")
    @patch("src.retrieval.retrieve.SemanticAPI")
    def test_cross_encoder_runs_only_for_discovery(self, semantic, model):
        docs = [item(str(i), 0) for i in range(7)]
        semantic.return_value.candidates.return_value = [6, 5]
        model.return_value.score.side_effect = lambda q, rows: {
            c["chunk_id"]: float(c["chunk_id"]) for c in rows}
        config = dict(CONFIG, retrieval_ranking="api_anchor_context", retrieval_query_expansion=VI_CROSS)
        rt = retriever(docs, config=config)
        rt.search("sample.item_0() làm gì?", ["3.11"], "B")
        model.return_value.score.assert_not_called()
        diagnostics = {}
        result = rt.search("Làm sao vậy?", ["3.11"], "B", diagnostics=diagnostics)
        self.assertEqual(result[-1]["chunk_id"], "6")
        self.assertIn("cross_scores", diagnostics)
        model.return_value.score.assert_called_once()
