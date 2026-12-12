"""Exercise complete Streamlit interactions with deterministic service responses."""
import importlib.util
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from src.common import ROOT, DataError, empty_usage, read_jsonl
from src.history_actions import retry_saved_result
from src.llm_client import LLMError
from src.pipeline import Pipeline
from tests.fixtures import CONFIG, QueueClient, chunk, draft, retriever, verification, verdict


@unittest.skipUnless(importlib.util.find_spec("streamlit"), "Streamlit chưa được cài")
class AppWorkflowTests(unittest.TestCase):
    def setUp(self):
        from streamlit.testing.v1 import AppTest

        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.log = Path(temporary.name) / "ui.jsonl"
        self.index = retriever([chunk(), chunk("d310", "3.10")])
        self.index.search = Mock(wraps=self.index.search)
        self.client = QueueClient([])
        factory = patch("src.runtime.make_pipeline", side_effect=lambda **kwargs:
                        Pipeline(self.index, self.client, CONFIG, self.log, kwargs.get("interaction_id")))
        self.factory = factory.start()
        self.addCleanup(factory.stop)
        self.app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=20).run()
        self.assertFalse(self.app.exception)

    def submit(self, question, version="3.11", mode="B", compare=False):
        self.app.text_area[0].input(question)
        self.app.selectbox[0].select(version)
        label = next(v for v in self.app.selectbox[1].options if v.startswith(mode + " —"))
        self.app.selectbox[1].select(label)
        self.app.checkbox[0].set_value(compare)
        self.app.button[0].click().run()
        self.assertFalse(self.app.exception)
        return self.app.session_state["records"]

    def test_individual_modes_render_answers_and_original_source_links(self):
        for mode in "ABC":
            self.client.responses.append(draft())
            if mode == "C":
                self.client.responses.append(verification(verdict()))
            with self.subTest(mode=mode):
                rows = self.submit("q", mode=mode)
                self.assertEqual([(r["mode"], r["status"]) for r in rows], [(mode, "answer")])
                self.assertIn(rows[0]["answer"], [t.value for t in self.app.text])
                self.assertIn(chunk()["text"], [t.value for t in self.app.text])
                self.assertEqual(self.app.get("link_button")[0].proto.url, chunk()["url"])

    def test_new_question_and_version_replace_previous_result_and_sources(self):
        first = draft()
        first["claims"][0]["text"] = "FIRST RESULT"
        second = draft("d310", "3.10")
        second["claims"][0]["text"] = "SECOND RESULT"
        self.client.responses.extend([first, second])
        old = self.submit("first question")[0]
        new = self.submit("second question", version="3.10")[0]
        self.assertNotEqual(old["run_id"], new["run_id"])
        self.assertEqual(new["question"], "second question")
        self.assertEqual(new["requested_versions"], ["3.10"])
        self.assertEqual([s["chunk_id"] for s in new["citations"]], ["d310"])
        self.assertNotIn(old["answer"], [t.value for t in self.app.text])
        self.assertIn(new["answer"], [t.value for t in self.app.text])
        self.assertEqual(self.app.get("link_button")[0].proto.url, chunk("d310", "3.10")["url"])

    def test_all_modes_compare_both_versions_and_show_each_source(self):
        claims = draft()["claims"] + draft("d310", "3.10")["claims"]
        response = {"status": "answer", "claims": claims}
        self.client.responses.extend([response, response, verification(verdict(), verdict(cid="c2", eid="d310"))])
        rows = self.submit("q", version="So sánh 3.10 và 3.11", compare=True)
        self.assertEqual([(r["mode"], r["status"]) for r in rows], [(m, "answer") for m in "ABC"])
        self.assertEqual(rows[2]["paired_b_run_id"], rows[1]["run_id"])
        self.assertEqual(rows[2]["draft_claims"], rows[1]["draft_claims"])
        self.assertEqual(rows[2]["evidence"], rows[1]["evidence"])
        def check_comparison():
            expected = [chunk("d310", "3.10")["url"], chunk()["url"]]
            self.assertEqual([link.proto.url for link in self.app.get("link_button")], expected * 3)
            for version in ("3.10", "3.11"):
                self.assertEqual([item.value for item in self.app.markdown].count(
                    f"**Nguồn trích từ tài liệu Python {version}**"), 3)

        check_comparison()
        with patch("src.history_ui.APPLICATION_LOG", self.log):
            self.app.sidebar.radio[0].set_value("Lịch sử hỏi đáp").run()
            self.assertFalse(self.app.exception)
            check_comparison()
        self.assertEqual([c["purpose"] for c in self.client.calls], ["generate", "generate", "verify"])

    def test_missing_comparison_citation_on_screen_and_in_saved_history(self):
        self.client.responses.append(draft())
        self.submit("q", version="So sánh 3.10 và 3.11")
        def check_sources():
            self.assertIn("Câu trả lời chưa trích đoạn nào từ tài liệu Python 3.10.",
                          [item.value for item in self.app.caption])
            self.assertEqual([link.proto.url for link in self.app.get("link_button")], [chunk()["url"]])

        check_sources()
        with patch("src.history_ui.APPLICATION_LOG", self.log):
            self.app.sidebar.radio[0].set_value("Lịch sử hỏi đáp").run()
            self.assertFalse(self.app.exception)
            check_sources()

    def test_input_policy_replaces_answers_without_calling_services(self):
        self.client.responses.append(draft())
        old = self.submit("q")[0]
        for query, version, status in (("q", "Chưa chọn", "clarify"),
                                       ("Python 3.12: q", "Chưa chọn", "out_of_scope"),
                                       ("Python 3.10: q", "3.11", "clarify")):
            with self.subTest(status=status, query=query):
                rows = self.submit(query, version=version, compare=True)
                self.assertTrue(all(r["status"] == status for r in rows))
                self.assertNotIn(old["answer"], [t.value for t in self.app.text])
                self.assertFalse(self.app.get("link_button"))
        self.assertEqual(len(self.client.calls), 1)
        self.index.search.assert_called_once()

    def test_compare_retry_can_fail_again_then_recover_with_the_same_b(self):
        usage = dict(empty_usage(), calls=1, usage_complete=False)
        self.client.responses.extend([draft(), draft(),
            LLMError("busy", usage, code=503, retryable=True),
            LLMError("busy again", usage, code=503, retryable=True), verification(verdict())])
        original = self.submit("q", compare=True)
        for status in ("error", "answer"):
            failed = self.app.session_state["records"][2]
            next(b for b in self.app.button if b.label == "Thử lại kiểm chứng").click().run()
            self.assertFalse(self.app.exception)
            rows = self.app.session_state["records"]
            self.assertEqual(rows[:2], original[:2])
            self.assertEqual(rows[2]["status"], status)
            self.assertEqual(rows[2]["verification_retry_of"], failed["run_id"])
            self.assertEqual(rows[2]["paired_b_run_id"], original[1]["run_id"])
        self.assertEqual(rows[2]["usage"]["calls"], 4)
        self.assertFalse(rows[2]["usage"]["usage_complete"])
        self.assertEqual(self.index.search.call_count, 2)
        self.assertEqual([c["purpose"] for c in self.client.calls],
                         ["generate", "generate", "verify", "verify", "verify"])
        self.assertEqual(len(read_jsonl(self.log)), 5)

    def test_startup_failure_clears_the_previous_answer(self):
        self.client.responses.append(draft())
        old = self.submit("q")[0]
        self.factory.side_effect = DataError("Thiếu cấu hình")
        self.assertEqual(self.submit("another question"), [])
        self.assertTrue(self.app.error)
        self.assertNotIn(old["answer"], [t.value for t in self.app.text])
        self.assertFalse(self.app.get("link_button"))

    def test_generation_error_shows_saved_passages_by_version_without_another_request(self):
        self.client.responses.append(LLMError("busy", code=503, retryable=True))
        failed, = self.submit("compare documents", version="So sánh 3.10 và 3.11")
        self.assertEqual((failed["status"], failed["citations"]), ("error", []))
        self.assertTrue(any("Bước tạo câu trả lời gặp lỗi" in caption.value for caption in self.app.caption))
        self.assertEqual([item.value for item in self.app.markdown if item.value.startswith("**Tài liệu Python")],
                         ["**Tài liệu Python 3.10**", "**Tài liệu Python 3.11**"])
        self.assertEqual([link.proto.url for link in self.app.get("link_button")],
                         [chunk("d310", "3.10")["url"], chunk()["url"]])
        self.app.run()
        self.assertFalse(self.app.exception)
        self.assertEqual(len(self.app.get("link_button")), 2)
        self.index.search.assert_called_once()
        self.assertEqual(len(self.client.calls), 1)

    def test_verification_refusal_shows_sources_and_missing_results_clear_previous_passages(self):
        self.client.responses.extend([draft(), verification(verdict(label="insufficient"))])
        refused, = self.submit("q", mode="C")
        self.assertEqual((refused["status"], refused["claims"], refused["citations"]),
                         ("insufficient_evidence", [], []))
        self.assertTrue(any("Bước kiểm chứng chưa xác nhận" in item.value for item in self.app.caption))
        self.assertEqual(len(self.app.get("link_button")), 1)

        self.index.search.return_value = []
        missing, = self.submit("no results")
        self.assertEqual(missing["status"], "insufficient_evidence")
        self.assertFalse(self.app.get("link_button"))
        self.assertTrue(any("Bước tra cứu chưa trả về" in item.value for item in self.app.caption))

        self.index.search.side_effect = DataError("Lỗi truy xuất giả lập")
        failed, = self.submit("retrieval error")
        self.assertEqual(failed["status"], "error")
        self.assertFalse(self.app.get("link_button"))
        self.assertTrue(any("Bước tra cứu gặp lỗi" in item.value for item in self.app.caption))

    def test_fallback_distinguishes_document_version_and_history_scope(self):
        history = dict(chunk("history", history=True), history_targets=["3.10"])
        self.index.search.return_value = [chunk(), history]
        self.client.responses.append({"status": "insufficient_evidence", "claims": []})
        self.submit("q", version="3.10", mode="A")
        self.assertTrue(any("Python 3.11 · ngoài phiên bản được hỏi" in heading.value for heading in self.app.markdown))
        self.assertTrue(any("Ghi chú lịch sử" in item.label for item in self.app.expander))
        self.assertTrue(any("Ghi chú lịch sử đã rà soát cho Python 3.10" in item.value for item in self.app.caption))
        self.assertFalse(any("Chưa tìm được đoạn phù hợp" in item.value for item in self.app.caption))

    def generation_retry(self):
        next(b for b in self.app.button if b.label == "Thử lại tạo câu trả lời").click().run()
        self.assertFalse(self.app.exception)
        return self.app.session_state["records"]

    def test_stale_form_does_not_repeat_retry_completed_from_history(self):
        self.client.model_id = "test-model"
        self.client.responses.extend([LLMError("busy", code=503, retryable=True), draft()])
        failed = self.submit("q", mode="B")[0]
        recovered = retry_saved_result(self.log, failed["run_id"])[0]
        self.assertEqual(recovered["status"], "answer")
        self.generation_retry()
        self.assertTrue(any("lịch sử" in e.value for e in self.app.error))
        self.assertEqual(len(self.client.calls), 2)
        self.assertEqual(len(read_jsonl(self.log)), 2)

    def test_individual_generation_retries_keep_the_submitted_question_and_sources(self):
        for mode in "AB":
            with self.subTest(mode=mode):
                self.index.search.reset_mock()
                self.client.responses.extend([LLMError("busy", dict(empty_usage(), calls=1, usage_complete=False),
                                                       code=503, retryable=True), draft()])
                failed = self.submit("original question", mode=mode)[0]
                self.app.text_area[0].input("unsent edit")
                self.app.selectbox[0].select("3.10")
                recovered = self.generation_retry()[0]
                self.assertEqual(recovered["question"], "original question")
                self.assertEqual(recovered["requested_versions"], ["3.11"])
                self.assertEqual(recovered["status"], "answer")
                self.assertEqual(recovered["generation_retry_of"], failed["run_id"])
                self.assertEqual(recovered["evidence"], failed["evidence"])
                self.assertEqual(recovered["usage"]["calls"], 2)
                self.index.search.assert_called_once()

    def test_retry_a_keeps_successful_b_and_c_unchanged(self):
        self.client.responses.extend([LLMError("busy", code=503, retryable=True), draft(),
                                      verification(verdict()), draft()])
        original = self.submit("q", compare=True)
        recovered = self.generation_retry()
        self.assertEqual(recovered[0]["status"], "answer")
        self.assertEqual(recovered[1:], original[1:])
        self.assertEqual(self.index.search.call_count, 2)
        self.assertEqual([c["purpose"] for c in self.client.calls], ["generate", "generate", "verify", "generate"])

    def test_retry_b_keeps_a_and_pairs_new_c_then_allows_verifier_retry(self):
        usage = dict(empty_usage(), calls=1, usage_complete=False)
        self.client.responses.extend([draft(), LLMError("busy B", usage, code=503, retryable=True),
                                      draft(), LLMError("busy C", usage, code=503, retryable=True), verification(verdict())])
        original = self.submit("q", compare=True)
        self.assertEqual([r["status"] for r in original], ["answer", "error", "error"])
        self.assertEqual(sum(b.label == "Thử lại tạo câu trả lời" for b in self.app.button), 1)
        recovered = self.generation_retry()
        self.assertEqual(recovered[0], original[0])
        self.assertEqual(recovered[1]["status"], "answer")
        self.assertEqual(recovered[2]["paired_b_run_id"], recovered[1]["run_id"])
        self.assertEqual(recovered[1]["generation_retry_of"], original[1]["run_id"])
        self.assertNotIn(original[1]["run_id"], self.app.session_state["b_drafts"])
        next(b for b in self.app.button if b.label == "Thử lại kiểm chứng").click().run()
        self.assertFalse(self.app.exception)
        final = self.app.session_state["records"]
        self.assertEqual(final[:2], recovered[:2])
        self.assertEqual(final[2]["status"], "answer")
        self.assertEqual(final[2]["usage"]["calls"], 4)
        self.assertFalse(final[2]["usage"]["usage_complete"])
        self.assertEqual(self.index.search.call_count, 2)
        self.assertEqual([c["purpose"] for c in self.client.calls], ["generate", "generate", "generate", "verify", "verify"])

    def test_c_only_recovers_hidden_b_after_two_generation_failures(self):
        usage = dict(empty_usage(), calls=1, usage_complete=False)
        self.client.responses.extend([LLMError("busy", usage, code=503, retryable=True),
                                      LLMError("busy again", usage, code=503, retryable=True),
                                      draft(), verification(verdict())])
        self.submit("q", mode="C")
        for expected in ("error", "answer"):
            rows = self.generation_retry()
            self.assertEqual([(r["mode"], r["status"]) for r in rows], [("C", expected)])
            self.assertEqual(len(self.app.session_state["b_drafts"]), 1)
            self.assertIn(rows[0]["paired_b_run_id"], self.app.session_state["b_drafts"])
        self.assertEqual(rows[0]["usage"]["calls"], 4)
        self.index.search.assert_called_once()

    def test_permanent_generation_errors_offer_no_retry_in_any_mode(self):
        for mode in "ABC":
            with self.subTest(mode=mode):
                self.client.responses.append(LLMError("unauthorized", code=401))
                self.assertEqual(self.submit("q", mode=mode)[0]["status"], "error")
                self.assertFalse(any(b.label.startswith("Thử lại") for b in self.app.button))

    def test_model_change_during_retry_keeps_the_previous_result_without_calling_service(self):
        self.client.model_id = "initial-model"
        self.client.responses.append(LLMError("busy", code=503, retryable=True))
        failed = self.submit("q")
        self.client.model_id = "changed-model"
        self.assertEqual(self.generation_retry(), failed)
        self.assertTrue(any("Model đã đổi" in error.value for error in self.app.error))
        self.assertEqual(len(self.client.calls), 1)
        self.index.search.assert_called_once()

    def test_permanent_verifier_failure_publishes_no_draft_or_retry_button(self):
        self.client.responses.extend([draft(), LLMError("unauthorized", code=401)])
        row = self.submit("q", mode="C")[0]
        self.assertEqual(row["status"], "error")
        self.assertFalse(row["claims"])
        self.assertFalse(row["citations"])
        self.assertFalse(any(b.label == "Thử lại kiểm chứng" for b in self.app.button))
        self.assertNotIn(draft()["claims"][0]["text"], [t.value for t in self.app.text])

    def test_scanner_looks_up_one_selected_rule_and_keeps_editor_on_index_error(self):
        with patch("src.compatibility_ui.lookup_sources") as lookup:
            self.app.radio[0].set_value("Kiểm tra tương thích").run()
            self.app.selectbox[0].select("3.10").run()
            source = "import math\nfrom pathlib import Path\nmath.cbrt(8)\nPath('.').glob('*', case_sensitive=True)"
            self.app.text_area[0].input(source).run()
            lookup.assert_not_called()
            lookup.return_value = {"status": "ready", "evidence": [chunk()]}
            self.app.button[0].click().run()
            self.assertEqual(lookup.call_args.args[:3], ("math.cbrt trong Python 3.11", ["3.11"], "B"))
            self.assertIn(chunk()["text"], [t.value for t in self.app.text])
            lookup.side_effect = DataError("Chỉ mục bị lỗi")
            self.app.button[1].click().run()
            self.assertEqual(lookup.call_args.args[:3], ("pathlib.Path.glob trong Python 3.10", ["3.10"], "B"))
            self.assertFalse(self.app.exception)
            self.assertTrue(self.app.error)
            self.assertNotIn(chunk()["text"], [t.value for t in self.app.text])
            self.assertEqual(self.app.text_area[0].value, source)
            self.assertEqual(len(self.app.warning), 2)
        self.factory.assert_not_called()

    def test_source_lookup_failure_clears_the_previous_passages(self):
        self.app.radio[0].set_value("Tra cứu nguồn").run()
        result = {"status": "ready", "versions": ["3.11"], "question": "q", "evidence": [chunk()]}
        with patch("src.retrieve.lookup_sources", side_effect=[result, DataError("Chỉ mục bị lỗi")]):
            self.app.text_area[0].input("q")
            self.app.selectbox[0].select("3.11")
            self.app.button[0].click().run()
            self.assertFalse(self.app.exception)
            self.assertIn(chunk()["text"], [t.value for t in self.app.text])
            self.app.text_area[0].input("another source question")
            self.app.button[0].click().run()
        self.assertFalse(self.app.exception)
        self.assertTrue(self.app.error)
        self.assertFalse(self.app.expander)
        self.assertNotIn(chunk()["text"], [t.value for t in self.app.text])
        self.factory.assert_not_called()
