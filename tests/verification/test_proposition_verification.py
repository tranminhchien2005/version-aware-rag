import copy
import unittest

from src.core.common import DataError
from src.core.pipeline import Pipeline
from src.verification.verify import aggregate_propositions, proposition_units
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

    def test_timeout_condition_and_subject_apply_to_both_predicates(self):
        original = dict(claim("Trong Python 3.10, khi xảy ra timeout, asyncio.wait_for sẽ hủy task "
                              "(cancels the task) và raise ngoại lệ asyncio.TimeoutError."),
                        applies_to=["3.10"], evidence_ids=["doc310"])
        units, parents = proposition_units([original])
        self.assertEqual([unit["text"] for unit in units], [
            "Trong Python 3.10, khi xảy ra timeout, asyncio.wait_for sẽ hủy task (cancels the task).",
            "Trong Python 3.10, khi xảy ra timeout, asyncio.wait_for sẽ raise ngoại lệ asyncio.TimeoutError.",
        ])
        self.assertEqual(parents, {"c1.p1": "c1", "c1.p2": "c1"})
        self.assertTrue(all(unit["applies_to"] == ["3.10"] and unit["evidence_ids"] == ["doc310"] for unit in units))

    def test_api_availability_and_definition_can_be_verified_separately(self):
        units, _ = proposition_units([claim("Trong Python 3.11, typing.Self đã có sẵn trong module typing "
                                             "và là một kiểu đặc biệt dùng để biểu diễn lớp hiện tại.")])
        self.assertEqual([unit["text"] for unit in units], [
            "Trong Python 3.11, typing.Self đã có sẵn trong module typing.",
            "Trong Python 3.11, typing.Self là một kiểu đặc biệt dùng để biểu diễn lớp hiện tại.",
        ])

    def test_archived_api_availability_with_explicit_anaphora(self):
        original = dict(claim("Trong Python 3.11, math.cbrt đã có sẵn trong module math và hàm này "
                              "trả về căn bậc ba của x."),
                        evidence_ids=["ch_553ec7ccf0df81e6f28d", "hist_2b32ca10cdfb42f71f5a"])
        units, parents = proposition_units([original])
        self.assertEqual([unit["text"] for unit in units], [
            "Trong Python 3.11, math.cbrt đã có sẵn trong module math.",
            "Trong Python 3.11, math.cbrt trả về căn bậc ba của x.",
        ])
        self.assertEqual(parents, {"c1.p1": "c1", "c1.p2": "c1"})
        self.assertTrue(all(unit["applies_to"] == original["applies_to"] and
                            unit["evidence_ids"] == original["evidence_ids"] for unit in units))

    def test_archived_context_actions_keep_each_condition(self):
        units, _ = proposition_units([claim(
            "Trong Python 3.11, contextlib.chdir thay đổi thư mục làm việc hiện tại khi bước vào context manager "
            "và khôi phục lại thư mục cũ khi thoát ra.")])
        self.assertEqual([unit["text"] for unit in units], [
            "Trong Python 3.11, contextlib.chdir thay đổi thư mục làm việc hiện tại khi bước vào context manager.",
            "Trong Python 3.11, contextlib.chdir khôi phục lại thư mục cũ khi thoát ra.",
        ])

    def test_coordination_with_ambiguous_scope_remains_whole(self):
        for text in (
            "demo.cancel không hủy task và ném lỗi.",
            "demo.cancel hủy task và ném lỗi khi timeout.",
            "demo.cancel hủy task và ném lỗi hoặc trả về None.",
            "demo.cancel hủy task và ném lỗi trong Python 3.12.",
            "demo.cancel hủy task và asyncio.wait_for ném lỗi.",
            "demo.cancel hủy task và callback.",
            "demo.cancel hủy task (và ném lỗi).",
            "demo.cancel hủy task. Chú thích: A và ném lỗi.",
            "demo.cancel hủy task được đặt tên 'A và ném lỗi'.",
            "demo.cancel hủy task chỉ khi active và ném lỗi.",
            "Nếu demo.cancel hủy task và ném lỗi thì ta ghi log.",
            "contextlib.chdir thay đổi thư mục làm việc hiện tại khi bước vào context manager "
            "và không khôi phục lại thư mục cũ khi thoát ra.",
            "contextlib.chdir thay đổi thư mục làm việc hiện tại khi bước vào context manager "
            "và khôi phục lại thư mục cũ khi thoát ra nếu bật tùy chọn.",
            "math.cbrt đã có sẵn trong module math và hàm này trả về x khi có điều kiện.",
            "math.cbrt đã có sẵn trong module math và math.sqrt trả về căn bậc hai của x.",
            "demo.module có sẵn một hàm đọc tệp và hàm này trả về chuỗi.",
        ):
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

    def test_timeout_with_wrong_exception_is_rejected_even_when_cancellation_is_supported(self):
        source = dict(chunk("wait_for"), text="If a timeout occurs, it cancels the task and raises TimeoutError.")
        raw = {"text": "Khi xảy ra timeout, asyncio.wait_for hủy task và ném ngoại lệ ValueError.",
               "applies_to": ["3.11"], "evidence_ids": ["wait_for"]}
        client = QueueClient([{"status": "answer", "claims": [raw]},
                              verification(verdict(cid="c1.p1", eid="wait_for"),
                                           verdict(cid="c1.p2", eid="wait_for", label="contradicted"))])
        pipeline = Pipeline(retriever([source]), client, CONFIG)
        b = pipeline.run("asyncio.wait_for làm gì khi quá thời gian chờ?", ["3.11"], "B")
        before = copy.deepcopy(b)
        c = pipeline.verify_b(b)
        self.assertEqual(c["status"], "insufficient_evidence")
        self.assertEqual(b, before)
        self.assertEqual(c["evidence"], b["evidence"])
        self.assertEqual([call["purpose"] for call in client.calls], ["generate", "verify"])
        self.assertEqual([part["label"] for part in c["verification"][0]["propositions"]],
                         ["supported", "contradicted"])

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
