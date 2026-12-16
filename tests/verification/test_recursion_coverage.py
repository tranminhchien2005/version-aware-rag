import unittest

from src.verification.evidence import contiguous_passages
from src.core.pipeline import Pipeline
from src.verification.verify import recursion_coverage
from tests.fixtures import CONFIG, QueueClient, retriever, verdict, verification
from tests.retrieval.test_api_retrieval import api_chunk


QUESTION = "demo.walk xử lý cấu trúc lồng nhau thế nào và xử lý các đối tượng khác ra sao?"


def sources(version="3.11"):
    bodies = ("Converts the dataclass obj to a dict. dataclasses, dicts,\n",
              "lists, and tuples are recursed into. Other objects are copied with copy.deepcopy().")
    items, start = [], 0
    for i, body in enumerate(bodies):
        items.append(dict(api_chunk(f"source-{version}-{i}", "demo.walk", version), parent_id="parent-" + version,
                          parent_start=start, parent_end=start + len(body), text="demo.walk\nRepeated note.\n" + body))
        start += len(body)
    return items


def claims(types="dataclasses, dicts, lists và tuples", version="3.11"):
    return [{"claim_id": "c1", "text": "Chuyển dataclass ngoài cùng thành dict.", "applies_to": [version], "evidence_ids": [f"source-{version}-0"]},
            {"claim_id": "c2", "text": "Đệ quy vào " + types + ".", "applies_to": [version], "evidence_ids": [f"source-{version}-0", f"source-{version}-1"]},
            {"claim_id": "c3", "text": "Đối tượng khác được sao chép bằng copy.deepcopy().", "applies_to": [version], "evidence_ids": [f"source-{version}-1"]}]


class RecursionCoverageTests(unittest.TestCase):
    def check(self, values, evidence=None, question=QUESTION, versions=None):
        return recursion_coverage(question, versions or ["3.11"], values, sources() if evidence is None else evidence)

    def test_missing_dict_is_not_replaced_by_outer_result_type(self):
        coverage = self.check(claims("dataclasses, lists và tuples"))
        self.assertFalse(coverage["complete"])
        self.assertEqual(coverage["missing_requirements"], [{"version": "3.11", "recursed_types": ["dict"]}])

    def test_nested_dataclasses_cannot_be_replaced_by_outer_dataclass_conversion(self):
        coverage = self.check(claims("dicts, lists và tuples"))
        self.assertEqual(coverage["missing_requirements"][0]["recursed_types"], ["dataclass"])

    def test_complete_lists_and_vietnamese_aliases_are_accepted(self):
        for text in ("dataclasses, dicts, lists và tuples", "dataclass, từ điển, danh sách và tuple"):
            with self.subTest(text=text):
                self.assertIsNone(self.check(claims(text)))

    def test_comparison_checks_each_version_separately(self):
        values = claims(version="3.10") + claims("dataclasses, lists và tuples")
        coverage = self.check(values, sources("3.10") + sources(), versions=["3.10", "3.11"])
        self.assertEqual(coverage["missing_requirements"], [{"version": "3.11", "recursed_types": ["dict"]}])

    def test_only_adjacent_passages_from_the_same_parent_are_joined(self):
        docs = sources()
        self.assertIn("dataclasses, dicts,\nlists, and tuples", list(contiguous_passages(docs[::-1]))[0])
        for field, value in (("parent_id", "elsewhere"), ("source_version", "3.10"), ("parent_start", 999)):
            with self.subTest(field=field):
                split = [docs[0], dict(docs[1], **{field: value})]
                # No inference of dataclass/dict across the absent span or source.
                coverage = self.check(claims("lists và tuples"), split)
                self.assertIsNone(coverage)

    def test_unrelated_questions_and_source_sections_do_not_trigger_the_guard(self):
        for question in ("demo.walk trả về kiểu gì?", "demo.other xử lý đệ quy thế nào?"):
            self.assertIsNone(self.check(claims("lists và tuples"), question=question))

    def test_missing_source_requirement_refuses_without_a_semantic_call(self):
        values = claims("dataclasses, lists và tuples")
        raw = [{k: v for k, v in c.items() if k != "claim_id"} for c in values]
        client = QueueClient([{"status": "answer", "claims": raw}])
        pipe = Pipeline(retriever(sources()), client, CONFIG)
        b = pipe.run(QUESTION, ["3.11"], "B")
        c = pipe.verify_b(b)
        self.assertEqual(b["status"], "answer")
        self.assertEqual(c["status"], "insufficient_evidence")
        self.assertEqual(c["draft_claims"], b["draft_claims"])
        self.assertEqual(c["evidence"], b["evidence"])
        self.assertEqual(c["incremental_usage"]["calls"], 0)
        self.assertEqual(c["verification"], [])
        self.assertFalse(c["claims"])
        self.assertIn("dict", c["question_coverage"]["reason"])
        self.assertEqual(len(client.calls), 1)

    def test_complete_scope_still_requires_semantic_verification_of_other_claims(self):
        values = claims()
        raw = [{k: v for k, v in c.items() if k != "claim_id"} for c in values]
        judgments = [verdict(cid=c["claim_id"], eid=c["evidence_ids"][0]) for c in values]
        judgments[-1]["label"] = "contradicted"
        client = QueueClient([{"status": "answer", "claims": raw}, verification(*judgments)])
        c = Pipeline(retriever(sources()), client, CONFIG).run(QUESTION, ["3.11"], "C")
        self.assertEqual(len(client.calls), 2)
        self.assertEqual(c["status"], "insufficient_evidence")
        self.assertEqual(len(c["verification"]), 3)


if __name__ == "__main__":
    unittest.main()
