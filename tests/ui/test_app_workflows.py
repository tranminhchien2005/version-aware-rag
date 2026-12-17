"""Exercise complete Streamlit interactions with deterministic service responses."""
import importlib.util
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from src.core.common import ROOT, DataError, empty_usage, read_jsonl
from src.ui.history_actions import retry_saved_result
from src.generation.llm_client import LLMError
from src.core.pipeline import Pipeline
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
        factory = patch("src.core.runtime.make_pipeline", side_effect=lambda **kwargs:
                        Pipeline(self.index, self.client, CONFIG, self.log, kwargs.get("interaction_id")))
        self.factory = factory.start()
        self.addCleanup(factory.stop)
        self.app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=20).run()
        self.assertFalse(self.app.exception)

    def test_examples_fill_the_form_without_sending_a_question(self):
        for version, phrase in (("3.10", "JSON"), ("3.11", "tomllib.loads"),
                                ("So sánh 3.10 và 3.11", "math.cbrt")):
            self.app.button(key="example_" + version).click().run()
            self.assertFalse(self.app.exception)
            self.assertIn(phrase, self.app.text_area(key="question_text").value)
            self.assertEqual(self.app.selectbox(key="requested_version").value, version)
        self.factory.assert_not_called()
        self.index.search.assert_not_called()
        self.assertFalse(self.log.exists())
        self.client.responses.append(draft())
        self.app.text_area(key="question_text").input("Câu hỏi đã sửa")
        self.app.selectbox(key="requested_version").select("3.11")
        self.app.button[0].click().run()
        self.assertEqual(self.app.session_state["records"][0]["question"], "Câu hỏi đã sửa")

    def test_source_example_does_not_start_a_gemini_request(self):
        self.app.radio(key="app_view").set_value("Tra cứu nguồn").run()
        self.app.button(key="example_3.11").click().run()
        self.assertEqual(self.app.text_area(key="question_text").value, "tomllib.loads")
        self.assertEqual(self.app.selectbox(key="requested_version").value, "3.11")
        self.assertFalse(self.app.exception)
        self.factory.assert_not_called()
        self.assertFalse(self.client.calls)

    def test_each_tool_has_a_walkthrough_in_the_main_area(self):
        for view in self.app.sidebar.radio(key="app_view").options:
            with self.subTest(view=view):
                self.app.sidebar.radio(key="app_view").set_value(view).run()
                self.assertFalse(self.app.exception)
                guide = self.app.main.get("popover")[0]
                self.assertEqual(guide.proto.popover.label, "Cách dùng")
                instructions = [item.value for item in guide.markdown]
                for number in (1, 2, 3):
                    self.assertTrue(any(text.startswith(f"**{number}.**") for text in instructions))
        self.factory.assert_not_called()
        self.assertFalse(self.client.calls)

    def test_source_shortcut_waits_for_submit_and_reset_does_not_search_again(self):
        result = {"status": "ready", "question": "tomllib.loads", "evidence": [chunk()]}
        with patch("src.retrieval.retrieve.lookup_sources", return_value=result) as lookup:
            self.app.button(key="open_source_form").click().run()
            self.assertEqual(self.app.radio(key="app_view").value, "Tra cứu nguồn")
            self.assertEqual(self.app.text_area(key="question_text").value, "tomllib.loads")
            self.assertEqual(self.app.selectbox(key="requested_version").value, "3.11")
            lookup.assert_not_called()
            self.app.button[0].click().run()
            self.assertIn(chunk()["text"], [item.value for item in self.app.text])
            self.app.button(key="new_query").click().run()
            self.assertFalse(self.app.exception)
            self.assertFalse(self.app.expander)
            self.assertEqual(self.app.text_area(key="question_text").value, "")
            self.assertEqual(self.app.selectbox(key="requested_version").value, "Chưa chọn")
            lookup.assert_called_once()
        self.factory.assert_not_called()
        self.assertFalse(self.client.calls)

    def test_failed_answer_can_be_read_as_sources_without_repeating_the_call(self):
        self.client.responses.append(LLMError("busy", code=503, retryable=True))
        record, = self.submit("q", version="So sánh 3.10 và 3.11")
        self.assertEqual(record["status"], "error")
        self.app.selectbox(key="requested_version").select("3.10")
        self.app.button(key="open_source_form").click().run()
        self.assertFalse(self.app.exception)
        self.assertEqual(self.app.radio(key="app_view").value, "Tra cứu nguồn")
        self.assertEqual(self.app.selectbox(key="requested_version").value, "So sánh 3.10 và 3.11")
        self.assertEqual(self.app.text_area(key="question_text").value, "q")
        self.assertEqual(len(self.client.calls), 1)
        self.assertEqual(len(read_jsonl(self.log)), 1)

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
        import streamlit as st

        claims = draft()["claims"] + draft("d310", "3.10")["claims"]
        response = {"status": "answer", "claims": claims}
        self.client.responses.extend([response, response, verification(verdict(), verdict(cid="c2", eid="d310"))])
        rows = self.submit("q [ghi chú]", version="So sánh 3.10 và 3.11", compare=True)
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

        def check_downloads(download, scope="Tất cả"):
            txt, md = [call.kwargs for call in download.call_args_list[-2:]]
            suffix = "" if scope == "Tất cả" else f"-{scope.lower()}"
            self.assertEqual(txt["file_name"], f"ket-qua-hoi-dap{suffix}.txt")
            self.assertEqual(md["file_name"], f"ket-qua-hoi-dap{suffix}.md")
            self.assertEqual((txt["on_click"], md["on_click"]), ("ignore", "ignore"))
            self.assertEqual(md["mime"], "text/markdown")
            self.assertIn(r"q \[ghi chú\]", md["data"])
            if scope in ("Tất cả", "C"):
                self.assertIn("### Kiểm chứng của C", md["data"])
                self.assertIn("Độ phủ câu hỏi · Đủ ý", md["data"])
                self.assertIn("Nhận định c1 · **Có căn cứ**", md["data"])
                self.assertIn("Nhận định c2 · **Có căn cứ**", md["data"])
            else:
                self.assertNotIn("### Kiểm chứng của C", md["data"])
            for row in rows:
                heading = f"Cấu hình {row['mode']} · Có câu trả lời"
                if scope in ("Tất cả", row["mode"]):
                    self.assertIn(heading, txt["data"])
                    self.assertIn(f"Mã lượt · {row['run_id']}", txt["data"])
                    self.assertIn(f"Mã lượt · {row['run_id']}", md["data"])
                    self.assertIn(row["answer"], txt["data"])
                    self.assertIn("## " + heading, md["data"])
                else:
                    self.assertNotIn(heading, txt["data"])
                    self.assertNotIn(heading, md["data"])
            for version, cid in (("3.10", "d310"), ("3.11", "d311")):
                url = chunk(version=version)["url"]
                self.assertIn(f"Nguồn trích từ tài liệu Python {version}", txt["data"])
                self.assertIn(url, txt["data"])
                self.assertIn(f"[{cid}](<{url}>)", md["data"])
            return txt["data"], md["data"]

        def select_export_scope(scope):
            selector = next(radio for radio in self.app.radio if radio.label == "Kết quả cần tải")
            self.assertEqual(selector.options, ["Tất cả", "A", "B", "C"])
            selector.set_value(scope).run()
            self.assertFalse(self.app.exception)

        with patch("src.ui.source_ui.st.download_button", wraps=st.download_button) as download:
            self.app.run()
            check_comparison()
            self.assertEqual([button.proto.label for button in self.app.get("download_button")],
                             ["Tải kết quả hỏi đáp (.txt)", "Tải kết quả hỏi đáp (.md)"])
            exports = {"Tất cả": check_downloads(download)}
            for mode in "ABC":
                select_export_scope(mode)
                exports[mode] = check_downloads(download, mode)

        before = self.log.read_bytes()
        with (patch("src.ui.history_ui.APPLICATION_LOG", self.log),
              patch("src.ui.source_ui.st.download_button", wraps=st.download_button) as download):
            self.app.sidebar.radio[0].set_value("Lịch sử hỏi đáp").run()
            self.assertFalse(self.app.exception)
            check_comparison()
            for scope, expected in exports.items():
                select_export_scope(scope)
                self.assertEqual(check_downloads(download, scope), expected)
        self.assertEqual(self.log.read_bytes(), before)
        self.assertEqual([c["purpose"] for c in self.client.calls], ["generate", "generate", "verify"])

    def test_missing_comparison_citation_on_screen_and_in_saved_history(self):
        import streamlit as st

        self.client.responses.append(draft())
        self.submit("q", version="So sánh 3.10 và 3.11")
        def check_sources():
            self.assertIn("Câu trả lời chưa trích đoạn nào từ tài liệu Python 3.10.",
                          [item.value for item in self.app.caption])
            self.assertEqual([link.proto.url for link in self.app.get("link_button")], [chunk()["url"]])

        with patch("src.ui.source_ui.st.download_button", wraps=st.download_button) as download:
            self.app.run()
            check_sources()
            exported, markdown = [call.kwargs["data"] for call in download.call_args_list[-2:]]
            self.assertIn("Câu trả lời chưa trích đoạn nào từ tài liệu Python 3.10.", exported)
            self.assertNotIn(chunk("d310", "3.10")["url"], exported)
            self.assertIn("Câu trả lời chưa trích đoạn nào", markdown)
            self.assertNotIn(chunk("d310", "3.10")["url"], markdown)
        with patch("src.ui.history_ui.APPLICATION_LOG", self.log):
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
        import streamlit as st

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

        before = self.log.read_bytes()
        with (patch("src.ui.history_ui.APPLICATION_LOG", self.log),
              patch("src.ui.source_ui.st.download_button", wraps=st.download_button) as download):
            self.app.sidebar.radio[0].set_value("Lịch sử hỏi đáp").run()
            for record, status in ((original[2], "Lỗi xử lý"), (rows[2], "Có câu trả lời")):
                attempt = next(widget for widget in self.app.selectbox if widget.label == "Lần đã lưu")
                choices = [item for item in attempt.options if item.endswith(" · C · " + status)]
                attempt.set_value(choices[-1]).run()
                self.assertFalse(self.app.exception)
                txt, md = [call.kwargs for call in download.call_args_list[-2:]]
                self.assertIn(record["run_id"], txt["data"])
                self.assertIn(record["run_id"], md["data"])
                self.assertIn(record["created_at"], txt["data"])
                self.assertEqual(txt["file_name"], f"ket-qua-lan-luu-c-{record['run_id']}.txt")
                self.assertNotIn("Cấu hình A", txt["data"])
                self.assertNotIn("Cấu hình B", txt["data"])
                self.assertEqual("### Kiểm chứng của C" in md["data"], record["status"] == "answer")
            comparison = next(widget for widget in self.app.toggle if widget.label == "Đối chiếu hai lần đã lưu")
            comparison.set_value(True).run()
            self.assertFalse(self.app.exception)
            first = next(widget for widget in self.app.selectbox if widget.label == "Lần đã lưu")
            second = next(widget for widget in self.app.selectbox if widget.label == "Lần để đối chiếu")
            self.assertNotIn(first.value, second.options)
            self.assertTrue(second.value.endswith(" · C · Lỗi xử lý"))
            oldest_error = [item for item in second.options if item.endswith(" · C · Lỗi xử lý")][-1]
            second.set_value(oldest_error).run()
            self.assertFalse(self.app.exception)
            captions = [item.value for item in self.app.caption]
            self.assertIn(f"Mã lượt · {rows[2]['run_id']}", captions)
            self.assertIn(f"Mã lượt · {original[2]['run_id']}", captions)
            self.assertIn(original[2]["answer"], [item.value for item in self.app.text])
            self.assertIn(rows[2]["answer"], [item.value for item in self.app.text])
            exported = download.call_args.kwargs
            self.assertEqual(exported["file_name"], "doi-chieu-hai-lan-thu.md")
            self.assertIn("## Lần 1 · Cấu hình C · Có câu trả lời", exported["data"])
            self.assertIn("## Lần 2 · Cấu hình C · Lỗi xử lý", exported["data"])
            self.assertIn(rows[2]["run_id"], exported["data"])
            self.assertIn(original[2]["run_id"], exported["data"])
            self.assertIn(f"[d311](<{chunk()['url']}>)", exported["data"])
            self.assertNotIn(rows[1]["run_id"], exported["data"])
        self.assertEqual(self.log.read_bytes(), before)
        self.assertEqual(len(self.client.calls), 5)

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
        import streamlit as st

        self.client.responses.extend([draft(), verification(verdict(label="insufficient"))])
        with patch("src.ui.source_ui.st.download_button", wraps=st.download_button) as download:
            refused, = self.submit("q", mode="C")
            markdown = download.call_args.kwargs["data"]
            self.assertIn("Nhận định c1 · **Chưa đủ bằng chứng**", markdown)
            self.assertNotIn(draft()["claims"][0]["text"].rstrip("."), markdown)
            self.assertNotIn(chunk()["url"], markdown)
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
        with patch("src.ui.compatibility_ui.lookup_sources") as lookup:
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
        with patch("src.retrieval.retrieve.lookup_sources", side_effect=[result, DataError("Chỉ mục bị lỗi")]):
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
