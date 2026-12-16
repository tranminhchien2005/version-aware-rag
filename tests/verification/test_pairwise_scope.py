import unittest

from src.verification.pairwise_scope import pairwise_coverage, pairwise_examples
from src.core.pipeline import Pipeline
from tests.fixtures import CONFIG, QueueClient, retriever, verification, verdict
from tests.retrieval.test_api_retrieval import api_chunk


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

    def test_short_inputs_require_an_empty_iterator_rule_for_each_version(self):
        versions = ["3.10", "3.11"]
        rules = "Return successive overlapping pairs. It will be empty if the input iterable has fewer than two values."
        docs = [dict(api_chunk(version, "itertools.pairwise", version), text=rules) for version in versions]
        question = ("itertools.pairwise cho ra gì nếu đầu vào là [2, 5, 8]? "
                    "Nếu chỉ có [2] thì bộ lặp còn phần tử nào? Cho cả hai phiên bản.")
        self.assertEqual(pairwise_examples(question, versions, docs), [
            {"input": [2, 5, 8], "python_output": "[(2, 5), (5, 8)]"},
            {"input": [2], "python_output": "[]"},
        ])
        self.assertEqual(pairwise_examples("itertools.pairwise trả về gì với []?", versions, docs),
                         [{"input": [], "python_output": "[]"}])
        partial = [docs[0], dict(docs[1], text="Return successive overlapping pairs.")]
        self.assertEqual(len(pairwise_examples(question, versions, partial)), 1)
        self.assertEqual(len(pairwise_examples(question.replace("chỉ có [2]", "lọc rồi chỉ có [2]"), versions, docs)), 1)

    def test_pipeline_checks_short_case_for_all_versions(self):
        versions = ["3.10", "3.11"]
        rules = "Return successive overlapping pairs. It will be empty if the input iterable has fewer than two values."
        docs = [dict(api_chunk(version, "itertools.pairwise", version), text=rules) for version in versions]
        question = ("itertools.pairwise cho ra gì nếu đầu vào là [2, 5, 8]? "
                    "Nếu chỉ có [2] thì bộ lặp còn phần tử nào?")
        pairs = {"text": "Các cặp lần lượt là (2, 5), (5, 8).", "applies_to": versions, "evidence_ids": versions}
        empty = {"text": "Đầu vào chỉ có một phần tử thì bộ lặp rỗng.",
                 "applies_to": versions, "evidence_ids": versions}
        reply = verification(*(dict(verdict(cid), evidence_ids=versions) for cid in ("c1", "c2")))
        client = QueueClient([
            {"status": "answer", "claims": [pairs, dict(empty, applies_to=["3.10"], evidence_ids=["3.10"])]},
            {"status": "answer", "claims": [pairs, empty]},
            reply,
        ])
        pipeline = Pipeline(retriever(docs), client, CONFIG)
        b, c = pipeline.run_verified(question, versions)
        self.assertEqual(b["status"], "answer")
        self.assertEqual(c["status"], "insufficient_evidence")
        self.assertIn("[2]", c["question_coverage"]["reason"])
        self.assertIn("3.11", c["question_coverage"]["reason"])
        self.assertEqual(c["verification"], [])
        self.assertEqual(pipeline.run_verified(question, versions)[1]["status"], "answer")
        self.assertEqual([call["purpose"] for call in client.calls], ["generate", "generate", "verify"])
        for call in client.calls:
            self.assertEqual(call["payload"]["derived_pairwise_outputs"][-1],
                             {"input": [2], "python_output": "[]"})
