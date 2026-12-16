import copy
import unittest

from src.core.pipeline import Pipeline
from src.verification.verify import current_behavior_coverage
from tests.fixtures import CONFIG, QueueClient, chunk, retriever, verdict, verification


Q = "So sánh Python 3.10 và 3.11: demo.sample còn nhận set không hay bắt buộc phải là sequence?"
VERSIONS = ["3.10", "3.11"]


def claim(text, version="3.10", cid="c1"):
    return dict(claim_id=cid, text=text, applies_to=[version], evidence_ids=["d" + version.replace(".", "")])


class CurrentBehaviorCoverageTests(unittest.TestCase):
    def gap(self, text):
        return current_behavior_coverage(Q, VERSIONS, [claim(text), claim("Bắt buộc phải là sequence.", "3.11", "c2")])

    def test_warning_does_not_count_as_a_present_conclusion(self):
        gap = self.gap("Python 3.10 có cảnh báo Deprecated từ 3.9 rằng trong tương lai population phải là sequence.")
        self.assertEqual(gap["missing_current_behavior_versions"], ["3.10"])
        self.assertEqual(gap["current_behavior_claims"], {"3.10": [], "3.11": ["c2"]})

    def test_facts_in_a_reported_quote_are_not_present_conclusions(self):
        for text in ['Cảnh báo nói "set không còn được hỗ trợ" trong tương lai.',
                     'Cảnh báo nói “nhưng vẫn nhận set trong tương lai”.',
                     'Deprecated since 3.9: In the future, sets are no longer supported.',
                     'Trong tương lai API sẽ không nhận set.']:
            with self.subTest(text=text):
                self.assertIsNotNone(self.gap(text))

    def test_present_before_warning_is_enough(self):
        self.assertIsNone(self.gap("Trong Python 3.10 vẫn nhận set nhưng đã deprecated từ 3.9 và sẽ bị bỏ trong tương lai."))

    def test_uncertain_or_reported_argument_requirements_leave_a_gap(self):
        for text in ("Không rõ API có yêu cầu truyền length.",
                     "API sẽ cho phép bỏ length.", "Cảnh báo ghi rằng phải truyền length."):
            with self.subTest(text=text):
                self.assertEqual(self.gap(text)["missing_current_behavior_versions"], ["3.10"])

    def test_present_after_introductory_warning_is_enough(self):
        for text in ["Mặc dù deprecated từ 3.9, nhưng vẫn nhận set ở bản này.",
                     "Có cảnh báo về tương lai; hiện tại vẫn nhận set.",
                     "Deprecated since 3.9; currently accepts sets."]:
            with self.subTest(text=text):
                self.assertIsNone(self.gap(text))

    def test_negative_conclusion_and_shared_applicability_are_allowed(self):
        c = claim("API không nhận set, bắt buộc phải là sequence.")
        c["applies_to"] = VERSIONS
        self.assertIsNone(current_behavior_coverage(Q, VERSIONS, [c]))

    def test_direct_format_restriction_is_a_current_conclusion(self):
        for text in ["API giới hạn ở các định dạng do isoformat xuất ra.",
                     "API giới hạn trong các định dạng được mô tả.",
                     "The parser is limited to formats emitted by isoformat.",
                     "The parser is restricted to the documented input formats."]:
            with self.subTest(text=text):
                self.assertIsNone(self.gap(text))

    def test_reported_or_future_restrictions_are_not_current_conclusions(self):
        for text in ["Có cảnh báo rằng API giới hạn ở các định dạng này.",
                     "Trong tương lai API sẽ giới hạn ở các định dạng này.",
                     'Cảnh báo ghi "currently restricted to sequences".',
                     "API có vài giới hạn chưa rõ."]:
            with self.subTest(text=text):
                self.assertIsNotNone(self.gap(text))

    def test_completed_removal_is_a_current_conclusion(self):
        for text in ["Tham số tùy chọn đã bị loại bỏ ở phiên bản này.",
                     "Tham số đã được loại bỏ.", "Tham số đã loại bỏ ở phiên bản này.",
                     "Tham số chưa bị loại bỏ.",
                     "The optional parameter has been removed in this version.",
                     "The parameter was removed.", "The parameter has not been removed."]:
            with self.subTest(text=text):
                self.assertIsNone(self.gap(text))

    def test_future_warning_or_quoted_removal_is_not_a_current_conclusion(self):
        for text in ["Tham số sẽ bị loại bỏ.", "Tham số dự kiến bị loại bỏ.",
                     "Dự kiến tham số đã bị loại bỏ ở thời điểm đó.",
                     "The parameter will have been removed by then.",
                     "The parameter is expected to have been removed.",
                     "Có cảnh báo rằng tham số đã bị loại bỏ.",
                     'Cảnh báo nói “hiện tại tham số đã bị loại bỏ”.',
                     'Warning: "the parameter has been removed".',
                     "Tham số đã bị loại bỏ trong tương lai."]:
            with self.subTest(text=text):
                self.assertIsNotNone(self.gap(text))

    def test_hypothetical_or_uncertain_removal_is_not_a_current_conclusion(self):
        for text in ["Nếu tham số đã bị loại bỏ thì không cần mô tả callback.",
                     "Không rõ tham số đã bị loại bỏ hay chưa.",
                     "Tham số có thể đã bị loại bỏ.",
                     "It is unclear whether the parameter has been removed."]:
            with self.subTest(text=text):
                self.assertIsNotNone(self.gap(text))

    def test_removal_after_explicit_present_reset_is_a_current_conclusion(self):
        for text in ["Có cảnh báo deprecated; hiện tại tham số đã bị loại bỏ.",
                     "Có cảnh báo sẽ bỏ, nhưng tham số đã bị loại bỏ ở bản này.",
                     "Deprecated earlier; currently the parameter has been removed."]:
            with self.subTest(text=text):
                self.assertIsNone(self.gap(text))

    def test_completed_removal_does_not_cover_a_future_only_other_version(self):
        claims=[claim("Cảnh báo rằng tham số sẽ bị loại bỏ."),
                claim("Tham số đã bị loại bỏ.", "3.11", "c2")]
        gap=current_behavior_coverage(Q,VERSIONS,claims)
        self.assertEqual(gap['missing_current_behavior_versions'],['3.10'])
        self.assertEqual(gap['current_behavior_claims']['3.11'],['c2'])

    def test_removal_conclusion_does_not_override_a_contradicted_claim(self):
        claims=[claim("Tham số đã bị loại bỏ."),claim("Vẫn nhận tham số.",'3.11','c2')]
        client=QueueClient([dict(status='answer',claims=[{k:v for k,v in c.items() if k!='claim_id'} for c in claims]),
            verification(verdict(eid='d310',label='contradicted'),verdict(cid='c2',eid='d311'))])
        pipe=Pipeline(retriever([chunk('d310','3.10'),chunk()]),client,CONFIG)
        b=pipe.run(Q,VERSIONS,'B'); before=copy.deepcopy(b)
        c=pipe.verify_b(b)
        self.assertEqual(c['status'],'insufficient_evidence')
        self.assertTrue(c['question_coverage']['complete'])
        self.assertEqual(c['verification'][0]['label'],'contradicted')
        self.assertEqual(c['incremental_usage']['calls'],1)
        self.assertEqual(b,before)

    def test_API_identifier_is_not_an_acceptance_predicate(self):
        self.assertIsNone(current_behavior_coverage("So sánh demo.support() giữa hai phiên bản.", VERSIONS, []))
        self.assertIsNotNone(self.gap("demo.support có cảnh báo Deprecated rằng trong tương lai sẽ thay đổi."))

    def test_does_not_require_current_behavior_for_history_only_questions(self):
        for question, versions in [("So sánh mốc deprecated ở hai bản.", VERSIONS),
                                   ("So sánh mốc ngừng nhận set ở hai bản.", VERSIONS),
                                   ("Trong tương lai hai bản còn hỗ trợ set không?", VERSIONS),
                                   ("So sánh hai bản: trong tương lai sẽ nhận loại đầu vào nào?", VERSIONS),
                                   (Q, ["3.10"])]:
            self.assertIsNone(current_behavior_coverage(question, versions, []))

    def test_pipeline_veto_keeps_semantic_verdicts_and_exact_B(self):
        claims = [claim("Có cảnh báo Deprecated rằng trong tương lai phải là sequence."),
                  claim("Bắt buộc phải là sequence.", "3.11", "c2")]
        client = QueueClient([dict(status="answer", claims=[{k:v for k,v in c.items() if k!="claim_id"} for c in claims]),
                              verification(verdict(eid="d310"), verdict(cid="c2", eid="d311"))])
        pipe = Pipeline(retriever([chunk("d310", "3.10"), chunk()]), client, CONFIG)
        b = pipe.run(Q, VERSIONS, "B"); before = copy.deepcopy(b)
        c = pipe.verify_b(b)
        self.assertEqual(b, before)
        self.assertEqual(c["status"], "insufficient_evidence")
        self.assertTrue(c["semantic_question_coverage"]["complete"])
        self.assertEqual([v["label"] for v in c["verification"]], ["supported", "supported"])
        self.assertEqual(c["question_coverage"]["missing_current_behavior_versions"], ["3.10"])
        self.assertEqual(c["draft_claims"], b["draft_claims"])
        self.assertEqual(c["incremental_usage"]["calls"], 1)
