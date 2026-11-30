import copy
import unittest

from src.common import DataError
from src.pipeline import Pipeline
from src.verify import aggregate_propositions, proposition_units
from tests.fixtures import CONFIG, QueueClient, chunk, retriever, verdict, verification


def claim(text="demo.value vừa cố định bằng 1 vừa tự thay đổi theo cấu hình."):
    return {"claim_id": "c1", "text": text, "applies_to": ["3.11"], "evidence_ids": ["d311"]}


class PropositionTests(unittest.TestCase):
    def test_shared_subject_and_applicability_are_preserved(self):
        original = claim()
        before = copy.deepcopy(original)
        units, parents = proposition_units([original])
        self.assertEqual([u["text"] for u in units], ["demo.value cố định bằng 1.", "demo.value tự thay đổi theo cấu hình."])
        self.assertEqual(parents, {"c1.p1": "c1", "c1.p2": "c1"})
        self.assertTrue(all(u["applies_to"] == original["applies_to"] and u["evidence_ids"] == original["evidence_ids"] for u in units))
        self.assertEqual(original, before)

    def test_lists_negation_and_conditional_scope_are_not_blindly_split(self):
        for text in ["Đệ quy vào dict, list và tuple.", "demo.value không vừa X vừa Y.",
                     "demo.value không phải vừa X vừa Y.", "demo.value vừa X vừa Y hoặc Z.",
                     "demo.value vừa X vừa Y khi bật tùy chọn.", "demo.value vừa X vừa Y nếu bật tùy chọn."]:
            with self.subTest(text=text):
                self.assertEqual(proposition_units([claim(text)])[0], [claim(text)])

    def test_each_of_three_propositions_must_be_checked(self):
        units, parents = proposition_units([claim("demo.value vừa X vừa Y vừa Z.")])
        judgments = [verdict(cid=u["claim_id"]) for u in units]
        with self.assertRaises(DataError):
            aggregate_propositions([claim()], units, parents, judgments[:-1])
        self.assertEqual(aggregate_propositions([claim()], units, parents, judgments)[0]["label"], "supported")

    def test_one_failed_part_overrides_supported_parts(self):
        units, parents = proposition_units([claim()])
        for label in ["contradicted", "insufficient"]:
            judgments = [verdict(cid=units[0]["claim_id"]), verdict(cid=units[1]["claim_id"], label=label)]
            result = aggregate_propositions([claim()], units, parents, judgments)[0]
            self.assertEqual(result["label"], label)
            self.assertEqual(result["claim_id"], "c1")
            self.assertEqual(len(result["propositions"]), 2)

    def test_pipeline_rejects_false_part_without_mutating_B_or_new_calls(self):
        raw = {k: v for k, v in claim().items() if k != "claim_id"}
        client = QueueClient([{"status": "answer", "claims": [raw]},
            verification(verdict(cid="c1.p1"), verdict(cid="c1.p2", label="contradicted"))])
        pipe = Pipeline(retriever([chunk()]), client, CONFIG)
        b = pipe.run("X hay Y?", ["3.11"], "B")
        before = copy.deepcopy(b)
        c = pipe.verify_b(b)
        self.assertEqual(c["status"], "insufficient_evidence")
        self.assertEqual(b, before)
        self.assertEqual(c["draft_claims"], b["draft_claims"])
        self.assertEqual(c["evidence"], b["evidence"])
        self.assertEqual(c["incremental_usage"]["calls"], 1)
        self.assertEqual(len(c["verification"][0]["propositions"]), 2)

    def test_missing_proposition_verdict_is_an_error(self):
        raw = {k: v for k, v in claim().items() if k != "claim_id"}
        client = QueueClient([{"status": "answer", "claims": [raw]}, verification(verdict(cid="c1.p1"))])
        c = Pipeline(retriever(), client, CONFIG).run("q", ["3.11"], "C")
        self.assertEqual(c["status"], "error")
        self.assertEqual(c["claims"], [])

    def test_all_supported_parts_keep_the_original_answer(self):
        raw = {k: v for k, v in claim().items() if k != "claim_id"}
        client = QueueClient([{"status": "answer", "claims": [raw]},
                              verification(verdict(cid="c1.p1"), verdict(cid="c1.p2"))])
        pipe = Pipeline(retriever(), client, CONFIG)
        b = pipe.run("q", ["3.11"], "B")
        c = pipe.verify_b(b)
        self.assertEqual(c["status"], "answer")
        self.assertEqual(c["claims"], b["claims"])
        self.assertEqual(c["citations"], b["citations"])
