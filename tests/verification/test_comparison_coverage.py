import json
import unittest

from src.verification import verify
from src.core.common import ROOT
from src.core.pipeline import Pipeline
from tests.fixtures import CONFIG, QueueClient, chunk, draft, retriever, verdict, verification


class ComparisonCoverageTests(unittest.TestCase):
    def test_versioned_comparisons_with_missing_or_misattributed_evidence(self):
        cases = json.loads((ROOT / "data/benchmarks/comparison_dev_20261211.json").read_text(encoding="utf-8"))
        versions = ["3.10", "3.11"]
        for case in cases:
            sources = [row["source"] for row in case["references"]]
            self.assertEqual([source["source_version"] for source in sources], versions)
            for variant in ("complete", "missing", "wrong_source"):
                with self.subTest(question=case["id"], variant=variant):
                    rows = case["references"][:1] if variant == "missing" else case["references"]
                    claims = []
                    votes = []
                    for index, row in enumerate(rows):
                        source = sources[0] if variant == "wrong_source" else row["source"]
                        cid = source["chunk_id"]
                        claims.append({"text": row["expected"], "applies_to": [versions[index]],
                                       "evidence_ids": [cid]})
                        votes.append(verdict(cid=f"c{index + 1}", eid=cid))
                    client = QueueClient([{"status": "answer", "claims": claims}, verification(*votes)])
                    b, c = Pipeline(retriever(sources), client, CONFIG).run_verified(case["question"], versions)
                    self.assertEqual(b["status"], "answer")
                    self.assertEqual(c["paired_b_run_id"], b["run_id"])
                    self.assertEqual(c["draft_claims"], b["draft_claims"])
                    if variant == "complete":
                        self.assertEqual(c["status"], "answer")
                        self.assertEqual({s["chunk_id"] for s in c["citations"]},
                                         {s["chunk_id"] for s in sources})
                    else:
                        self.assertEqual(c["status"], "insufficient_evidence")
                        if variant == "missing":
                            self.assertEqual(c["missing_versions"], ["3.11"])
                        else:
                            self.assertTrue(any(v["claim_id"] == "c2" and v.get("rule_override")
                                                for v in c["verification"]))

    def test_affix_comparison_checks_the_no_match_result_for_every_version(self):
        question = "Bỏ đúng tiền tố khỏi chuỗi khác gì bỏ ký tự đầu theo tập ký tự?"
        old = dict(draft("d310", "3.10")["claims"][0],
                   text="str.removeprefix() giữ nguyên nội dung khi tiền tố không khớp.")
        new = dict(draft()["claims"][0], text="str.removeprefix() bỏ đúng tiền tố khi khớp.")
        response = {"status": "answer", "claims": [old, new]}
        client = QueueClient([response])
        b, c = Pipeline(retriever([chunk("d310", "3.10"), chunk()]), client, CONFIG).run_verified(
            question, ["3.10", "3.11"])
        self.assertEqual((b["status"], c["status"]), ("answer", "insufficient_evidence"))
        self.assertIn("không khớp ở Python 3.11", c["question_coverage"]["reason"])
        self.assertEqual(c["draft_claims"], b["draft_claims"])
        self.assertEqual(len(client.calls), 1)

    def test_complete_affix_comparison_and_concrete_example_reach_semantic_review(self):
        question = "Bỏ hậu tố cố định khác gì bỏ ký tự cuối của chuỗi theo tập ký tự?"
        for request, text in (
            (question, "str.removesuffix() bỏ hậu tố khớp. Ngược lại trả về bản sao của chuỗi gốc."),
            (question + " Đầu vào là 'abcxx'.", "str.removesuffix('xx') cho kết quả abc."),
        ):
            with self.subTest(request=request):
                response = draft()
                response["claims"][0]["text"] = text
                client = QueueClient([response, verification(verdict())])
                c = Pipeline(retriever(), client, CONFIG).run(request, ["3.11"], "C")
                self.assertEqual(c["status"], "answer")
                self.assertEqual([call["purpose"] for call in client.calls], ["generate", "verify"])

    def test_affix_draft_completes_missing_branch_using_the_correct_api_and_version(self):
        question = "Bỏ đúng hậu tố khỏi dữ liệu nhị phân khác gì bỏ byte cuối theo tập byte?"
        response = draft("d310", "3.10")
        response["claims"][0]["text"] = "bytes.removesuffix() giữ nguyên dữ liệu khi hậu tố không khớp."
        response["claims"].append(dict(draft()["claims"][0], text="bytes.removesuffix() bỏ đúng hậu tố khi khớp."))
        source = "Otherwise, return a copy of\nthe original binary data:"
        url = "https://docs.python.org/3.11/library/stdtypes.html#"
        evidence = [
            dict(chunk("d310", "3.10"), url=url.replace("3.11", "3.10") + "bytes.removesuffix", text=source),
            dict(chunk(), url=url + "bytes.removesuffix", text="If the binary data ends with the suffix string."),
            dict(chunk("wrong_api"), url=url + "bytes.removeprefix", text=source),
            dict(chunk("correct"), url=url + "bytes.removesuffix", text=source),
        ]
        client = QueueClient([response, verification(verdict(eid="d310"), verdict(cid="c2"),
                                                     verdict(cid="c3", eid="correct"))])
        b, c = Pipeline(retriever(evidence), client, CONFIG).run_verified(question, ["3.10", "3.11"])
        self.assertEqual((b["status"], c["status"]), ("answer", "answer"))
        self.assertEqual(b["draft_completions"], ["c3"])
        self.assertEqual(b["claims"][-1]["evidence_ids"], ["correct"])
        self.assertEqual(b["claims"][-1]["applies_to"], ["3.11"])
        self.assertIn("hậu tố không khớp", b["claims"][-1]["text"])
        self.assertEqual(c["claims"], b["claims"])
        self.assertEqual([call["purpose"] for call in client.calls], ["generate", "verify"])

    def test_verifier_rejects_draft_and_sources_about_the_opposite_string_end(self):
        cases = (
            ("Tôi muốn bỏ đúng cụm mở đầu của tên tệp. Nếu dùng một tập ký tự đầu thì khác gì?",
             "bytes.removesuffix", "bytes.removesuffix() bỏ một hậu tố ở phần cuối.", "phần đầu"),
            ("Làm sao xóa hậu tố xác định ở cuối chuỗi?", "str.lstrip",
             "Dùng str.lstrip() để bỏ các ký tự đầu.", "phần cuối"),
        )
        for question, symbol, text, expected_side in cases:
            with self.subTest(symbol=symbol):
                evidence = dict(chunk(), url="https://docs.python.org/3.11/library/stdtypes.html#" + symbol)
                reply = draft()
                reply["claims"][0]["text"] = text
                client = QueueClient([reply, verification(verdict())])
                b, c = Pipeline(retriever([evidence]), client, CONFIG).run_verified(question, ["3.11"])
                self.assertEqual((b["status"], c["status"]), ("answer", "insufficient_evidence"))
                self.assertEqual(c["draft_claims"], b["draft_claims"])
                self.assertEqual(c["paired_b_run_id"], b["run_id"])
                self.assertIn("Câu hỏi yêu cầu thao tác ở " + expected_side, c["question_coverage"]["reason"])
                self.assertEqual([call["purpose"] for call in client.calls], ["generate"])

    def test_verifier_leaves_correct_and_ambiguous_string_directions_to_semantic_review(self):
        cases = (
            ("Làm sao bỏ tiền tố khỏi chuỗi?", "str.removeprefix", "Dùng str.removeprefix() để bỏ tiền tố."),
            ("Bỏ ký tự ở đầu và ở cuối chuỗi khác nhau thế nào?", "str.rstrip", "str.rstrip() xử lý phía cuối."),
            ("Có dùng str.rstrip() để bỏ tiền tố được không?", "str.rstrip",
             "str.rstrip() xử lý phần cuối nên không bỏ tiền tố."),
            ("Làm sao bỏ tiền tố khỏi chuỗi?", "str.removeprefix",
             "Bỏ phần đầu bằng cách lấy lát cắt nếu khớp tiền tố. str.rstrip() dùng cho phần cuối."),
        )
        for question, symbol, text in cases:
            with self.subTest(question=question, text=text):
                evidence = dict(chunk(), url="https://docs.python.org/3.11/library/stdtypes.html#" + symbol)
                reply = draft()
                reply["claims"][0]["text"] = text
                client = QueueClient([reply, verification(verdict())])
                c = Pipeline(retriever([evidence]), client, CONFIG).run(question, ["3.11"], "C")
                self.assertEqual(c["status"], "answer")
                self.assertEqual([call["purpose"] for call in client.calls], ["generate", "verify"])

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
