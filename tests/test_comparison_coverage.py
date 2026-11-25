import unittest

from src import verify
from src.pipeline import Pipeline
from tests.fixtures import CONFIG, QueueClient, chunk, draft, retriever, verdict, verification


class ComparisonCoverageTests(unittest.TestCase):
    def test_one_supported_version_cannot_answer_a_two_version_question(self):
        client = QueueClient([draft(), draft(), verification(verdict())])
        _, b, c = Pipeline(retriever(), client, CONFIG).run_paired("So sánh", ["3.10", "3.11"])
        self.assertEqual(b["status"], "answer")
        self.assertEqual(c["verification"][0]["label"], "supported")
        self.assertEqual(c["status"], "insufficient_evidence")
        self.assertEqual(c["missing_versions"], ["3.10"])
        self.assertFalse(c["question_coverage"]["complete"])
        self.assertTrue(c["question_coverage"]["rule_override"])
        self.assertTrue(c["llm_calls"][-1]["response"]["question_coverage"]["complete"])
        self.assertEqual(c["draft_claims"], b["draft_claims"])

    def test_separate_supported_claims_cover_the_comparison(self):
        claims = draft()["claims"] + draft("d310", "3.10")["claims"]
        client = QueueClient([{"status": "answer", "claims": claims},
                              verification(verdict(), verdict(cid="c2", eid="d310"))])
        index = retriever([chunk(), chunk("d310", "3.10")], [[1., 0.], [0., 1.]])
        c = Pipeline(index, client, CONFIG).run("So sánh", ["3.10", "3.11"], "C")
        self.assertEqual(c["status"], "answer")

    def test_supported_claim_can_still_leave_the_question_unanswered(self):
        reason = "Bản nháp thiếu giá trị người dùng yêu cầu."
        question = "Giá trị hiện tại trên máy của tôi là gì?"
        client = QueueClient([draft(), verification(verdict(), complete=False, reason=reason)])
        c = Pipeline(retriever(), client, CONFIG).run(question, ["3.11"], "C")
        self.assertEqual(client.calls[1]["payload"]["question"], question)
        self.assertEqual(c["verification"][0]["label"], "supported")
        self.assertFalse(c["question_coverage"]["complete"])
        self.assertEqual(c["status"], "insufficient_evidence")
        self.assertIn(reason, c["answer"])
        self.assertTrue(c["draft_claims"])
        self.assertEqual((c["claims"], c["citations"]), ([], []))

    def test_invalid_or_missing_coverage_is_a_verifier_error(self):
        for assessment in (None, {"complete": "false", "reason": "x"}, {"complete": True, "reason": " "}):
            with self.subTest(assessment=assessment):
                reply = {"verdicts": [verdict()]}
                if assessment is not None:
                    reply["question_coverage"] = assessment
                c = Pipeline(retriever(), QueueClient([draft(), reply]), CONFIG).run("q", ["3.11"], "C")
                self.assertEqual(c["status"], "error")
                self.assertFalse(c["claims"])

    def test_rechecking_an_older_draft_records_the_new_verifier_only_on_c(self):
        client = QueueClient([draft(), verification(verdict())])
        pipe = Pipeline(retriever(), client, CONFIG)
        b = pipe.run("Cách lấy giá trị?", ["3.11"], "B")
        b["prompt_versions"]["verify"] = "previous-verifier"
        c = pipe.verify_b(b)
        self.assertEqual(c["status"], "answer")
        self.assertEqual(c["prompt_versions"]["verify"], verify.prompt_version())
        self.assertEqual(b["prompt_versions"]["verify"], "previous-verifier")
        self.assertEqual(c["paired_b_run_id"], b["run_id"])
