"""Older history remains searchable and replayable across record/page boundaries."""
import csv
import importlib.util
import io
import json
import unittest
from unittest.mock import Mock, patch

from src.core.common import ROOT, write_jsonl
from src.core.history import filter_history, load_history, paginate_history
from src.ui.history_actions import retry_saved_result
from tests.fixtures import draft
from tests.ui.test_history_retry import RetryFixture, busy


def saved_record(number, question=None, versions=None, status="answer"):
    return {"run_id": f"record-{number}", "created_at": "2026-11-26T00:00:00+00:00",
            "question": question or f"history question {number}", "requested_versions": versions or ["3.11"],
            "mode": "B", "status": status, "answer": f"saved answer {number}", "citations": []}


class PaginationFixture(RetryFixture):
    def append_fillers(self, count):
        with self.log.open("ab") as stream:
            for number in range(count):
                stream.write(json.dumps(saved_record(number)).encode() + b"\n")


class HistoryPaginationTests(PaginationFixture, unittest.TestCase):
    def test_default_reader_includes_records_older_than_500_without_changing_file(self):
        self.append_fillers(651)
        before = self.log.read_bytes()
        history = load_history(self.log)
        self.assertEqual(len(history["entries"]), 651)
        self.assertEqual(history["older_records"], 0)
        self.assertEqual(history["entries"][-1]["question"], "history question 0")
        self.assertEqual(len(load_history(self.log, limit=500)["entries"]), 500)
        self.assertEqual(self.log.read_bytes(), before)

    def test_every_entry_occurs_once_across_pages_in_latest_first_order(self):
        self.append_fillers(61)
        entries = load_history(self.log)["entries"]
        pages = [paginate_history(entries, number) for number in (1, 2, 3)]
        self.assertEqual([len(page["entries"]) for page in pages], [25, 25, 11])
        self.assertEqual([entry for page in pages for entry in page["entries"]], entries)
        self.assertEqual([(p["start"], p["end"]) for p in pages], [(1, 25), (26, 50), (51, 61)])

    def test_empty_pages_bounds_and_invalid_page_size(self):
        empty = paginate_history([], 100)
        self.assertEqual((empty["page"], empty["pages"], empty["start"], empty["end"]), (1, 1, 0, 0))
        self.assertEqual(paginate_history(list(range(30)), -2)["page"], 1)
        self.assertEqual(paginate_history(list(range(30)), 999)["page"], 2)
        for size in (0, -1, True, 2.5):
            with self.subTest(size=size), self.assertRaises(ValueError):
                paginate_history([], page_size=size)

    def test_b_and_c_stay_together_even_with_more_than_500_records_between_them(self):
        pipeline = self.initial([draft(), busy()])
        b = pipeline.run("old B with recent C", ["3.11"])
        self.append_fillers(501)
        c = pipeline.verify_b(b)
        entries = load_history(self.log)["entries"]
        first_page = paginate_history(entries)
        self.assertEqual(first_page["entries"][0]["records"], [b, c])
        self.assertFalse(first_page["entries"][0]["pending_verification"])

    def test_filters_search_the_full_history_before_pagination(self):
        write_jsonl(self.log, [saved_record("old", question="old target", versions=["3.10"], status="error")])
        self.append_fillers(600)
        filtered = filter_history(load_history(self.log)["entries"], "TARGET", ["3.10"], ["error"])
        page = paginate_history(filtered, 25)
        self.assertEqual(page["total"], 1)
        self.assertEqual(page["page"], 1)
        self.assertEqual(page["entries"][0]["question"], "old target")

    def test_old_failed_result_can_be_retried_and_stale_run_is_then_rejected(self):
        failed = self.initial([busy(), draft()]).run("old failed question", ["3.11"])
        self.append_fillers(600)
        self.assertEqual(load_history(self.log)["entries"][-1]["records"], [failed])
        recovered = retry_saved_result(self.log, failed["run_id"], self.factory)[0]
        current = load_history(self.log)["entries"][0]
        self.assertEqual(current["records"], [recovered])
        self.assertEqual(current["attempts"], [failed, recovered])
        factory = Mock()
        from src.core.common import DataError
        with self.assertRaises(DataError):
            retry_saved_result(self.log, failed["run_id"], factory)
        factory.assert_not_called()


@unittest.skipUnless(importlib.util.find_spec("streamlit"), "Streamlit chưa được cài")
class HistoryPaginationUiTests(PaginationFixture, unittest.TestCase):
    def setUp(self):
        super().setUp()
        log_patch = patch("src.ui.history_ui.APPLICATION_LOG", self.log)
        log_patch.start()
        self.addCleanup(log_patch.stop)

    def app(self):
        from streamlit.testing.v1 import AppTest
        app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=20).run()
        app.sidebar.radio[0].set_value("Lịch sử hỏi đáp").run()
        self.assertFalse(app.exception)
        return app

    def click(self, app, label):
        next(button for button in app.button if button.label == label).click().run()
        self.assertFalse(app.exception)

    def test_jump_and_previous_next_open_old_records_offline_without_stale_answers(self):
        self.append_fillers(601)
        before = self.log.read_bytes()
        with patch("src.core.runtime.make_pipeline") as pipeline, patch("src.core.runtime.make_retriever") as index:
            app = self.app()
            self.assertEqual(len(app.selectbox[0].options), 25)
            self.assertEqual(app.number_input[0].value, 1)
            self.click(app, "Trang sau")
            self.assertEqual(app.number_input[0].value, 2)
            self.click(app, "Trang trước")
            self.assertEqual(app.number_input[0].value, 1)
            app.number_input[0].set_value(25).run()
            self.assertFalse(app.exception)
            self.assertEqual(len(app.selectbox[0].options), 1)
            self.assertIn("history question 0", [text.value for text in app.text])
            self.click(app, "Trang trước")
            self.assertEqual(app.number_input[0].value, 24)
            self.assertNotIn("history question 0", [text.value for text in app.text])
            pipeline.assert_not_called()
            index.assert_not_called()
        self.assertEqual(self.log.read_bytes(), before)

    def test_old_filtered_match_resets_page_and_reset_returns_to_first_page(self):
        write_jsonl(self.log, [saved_record("old", question="old target", versions=["3.10"], status="error")])
        self.append_fillers(600)
        app = self.app()
        app.number_input[0].set_value(20).run()
        app.multiselect[0].set_value(["3.10"]).run()
        app.multiselect[1].set_value(["Lỗi xử lý"]).run()
        app.text_input[0].input("target").run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.selectbox[0].options), 1)
        self.assertIn("old target", [text.value for text in app.text])
        self.assertFalse(app.number_input)
        self.click(app, "Xóa bộ lọc")
        self.assertEqual(app.number_input[0].value, 1)
        self.assertEqual(len(app.selectbox[0].options), 25)

    def test_filtered_csv_includes_all_matching_pages_and_quotes_text(self):
        import streamlit as st

        rows = [saved_record(i, question=f"Đọc tệp {i}") for i in range(30)]
        rows[0]["question"] = '=CONCAT("Đọc tệp", " cũ")'
        rows.append(saved_record("excluded", question="Ghi tệp"))
        write_jsonl(self.log, rows)
        before = self.log.read_bytes()
        with patch("src.ui.history_ui.st.download_button", wraps=st.download_button) as download:
            app = self.app()
            app.text_input[0].input("doc tep").run()
            self.assertFalse(app.exception)
            self.assertEqual(len(app.selectbox[0].options), 25)
            export = next(call for call in reversed(download.call_args_list)
                          if call.args[0] == "Tải danh sách đã lọc (.csv)")
            data = export.kwargs["data"]()
            records = list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))
            self.assertTrue(data.startswith(b"\xef\xbb\xbf"))
            self.assertEqual([r["Mã lượt"] for r in records], [f"record-{i}" for i in reversed(range(30))])
            self.assertEqual(records[-1]["Câu hỏi"], "'" + rows[0]["question"])
            self.assertEqual(records[-1]["Trạng thái"], "answer")
        self.assertEqual(self.log.read_bytes(), before)

    def test_retry_on_old_page_moves_to_new_result_on_first_page_without_another_request(self):
        failed = self.initial([busy(), draft()]).run("old target failure", ["3.11"])
        self.append_fillers(600)
        with patch("src.core.runtime.make_pipeline", side_effect=self.factory) as factory:
            app = self.app()
            app.number_input[0].set_value(25).run()
            self.assertIn("old target failure", [text.value for text in app.text])
            self.click(app, "Thử lại tạo câu trả lời B")
            self.assertTrue(app.success)
            self.assertEqual(app.number_input[0].value, 1)
            self.assertIn("old target failure", [text.value for text in app.text])
            current = load_history(self.log)["entries"][0]["records"][0]
            self.assertEqual(current["generation_retry_of"], failed["run_id"])
            app.run()
            factory.assert_called_once()

    def test_shorter_journal_clamps_an_existing_page_number(self):
        self.append_fillers(60)
        app = self.app()
        app.number_input[0].set_value(3).run()
        write_jsonl(self.log, [saved_record(i) for i in range(30)])
        app.run()
        self.assertFalse(app.exception)
        self.assertEqual(app.number_input[0].value, 2)
        self.assertEqual(len(app.selectbox[0].options), 5)
