import unittest

from scripts.evaluate.context_trace import complete_rank, trace
from src.core.common import DataError


class ContextTraceTests(unittest.TestCase):
    def test_earliest_complete_alternative(self):
        groups = [["a", "c"], ["b"]]
        self.assertEqual(complete_rank(["a", "b", "c"], groups), 2)
        self.assertIsNone(complete_rank(["a"], groups))

    def test_budget_loss_and_missing_candidate_are_distinct(self):
        q = dict(question_id="q", acceptable_evidence_sets=[["a", "b"]])
        skip = dict(id="b", reason="budget", trial_tokens=12)
        p = dict(pre_context_ids=["a", "b"], ranked_ids=["a"], context_skips=[skip],
                 first_complete_rank=None, tokens=7, context_limit=10)
        urls = dict(a="u", b="v", c="w")
        p["api_candidates"] = [{"pool": ["c", "a"]}]
        self.assertEqual(trace(q, p, urls), dict(before=2, after=None, status="lost_in_context", pool_url_ranks=[2],
                                                skipped_gold=[skip]))
        p.update(pre_context_ids=["a"], context_skips=[])
        self.assertEqual(trace(q, p, urls)["status"], "partial_or_same_url")
        p.update(pre_context_ids=["c"], ranked_ids=["c"])
        self.assertEqual(trace(q, p, urls)["status"], "no_target_url")
        p.update(ranked_ids=["a"])
        with self.assertRaises(DataError):
            trace(q, p, urls)
