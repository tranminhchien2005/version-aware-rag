import unittest

from scripts.evaluate.compare_retrieval import measure, summarize
from src.core.common import DataError


class ProfileComparisonTests(unittest.TestCase):
    def setUp(self):
        self.questions = [dict(question_id="one", expected_action="answer", requested_versions=["3.11"],
                               source_urls=["u"], acceptable_evidence_sets=[["x", "y"]], group_id="g")]
        self.chunks = {k: dict(source_version="3.11", url="u") for k in "xy"}
        self.result = dict(ranked_ids=["x"], first_complete_rank=None, tokens=10, ms=12)
        self.profile = dict(config=dict(context_tokens_single=10),
                            rows=[dict(question_id="one", modes={"B": self.result})])

    def test_url_alone_is_not_complete(self):
        rows = measure(self.questions, self.profile, self.chunks, "B")
        self.assertEqual(summarize(rows)["url_hits"], 1)
        self.assertEqual(summarize(rows)["hits"], 0)
        self.result.update(ranked_ids=["x", "y"], first_complete_rank=2)
        rows.extend(measure(self.questions, self.profile, self.chunks, "B"))
        self.assertEqual(summarize(rows)["groups_any"], 1)
        self.assertEqual(summarize(rows)["groups_all"], 0)

    def test_reject_bad_profiles(self):
        for field, value in (("tokens", 11), ("first_complete_rank", 1), ("ranked_ids", ["x", "x"])):
            with self.subTest(field=field):
                original = self.result[field]
                self.result[field] = value
                with self.assertRaises(DataError):
                    measure(self.questions, self.profile, self.chunks, "B")
                self.result[field] = original
        self.chunks["x"]["source_version"] = "3.10"
        with self.assertRaises(DataError):
            measure(self.questions, self.profile, self.chunks, "B")
