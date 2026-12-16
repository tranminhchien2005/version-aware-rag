"""Latest-result filtering and explicit retries must agree about visible state."""
import copy
from datetime import date
import importlib.util
import unittest
import unicodedata
from unittest.mock import patch

from src.core.common import ROOT, append_jsonl
from src.core.history import COMPARISON_FILTER, UNSPECIFIED_VERSION_FILTER, filter_history
from tests.ui.test_history_retry import RetryFixture, busy
from tests.fixtures import draft


def entry(name, versions, statuses):
    return {"id": name, "question": name, "versions": versions,
            "records": [{"mode": mode, "status": status} for mode, status in zip("ABC", statuses)],
            "attempts": [{"status": "error"}]}


class HistoryFilterTests(unittest.TestCase):
    def setUp(self):
        self.entries = [entry("Tomllib old", ["3.10"], ["answer"]),
                        entry("Tomllib failed", ["3.11"], ["error"]),
                        entry("Compare Tomllib", ["3.10", "3.11"], ["answer", "error", "error"]),
                        entry("Missing version", [], ["clarify"]),
                        entry("Outside scope", ["3.12"], ["out_of_scope"])]

    def test_query_version_and_status_are_combined_without_mutation(self):
        before = copy.deepcopy(self.entries)
        matches = filter_history(self.entries, "  TOMLLIB  ", ["3.10"], ["error"])
        self.assertEqual([e["id"] for e in matches], ["Compare Tomllib"])
        self.assertEqual(self.entries, before)
        self.assertIs(matches[0], self.entries[2])

    def test_version_includes_questions_comparing_that_version(self):
        self.assertEqual([e["id"] for e in filter_history(self.entries, versions=["3.10"])],
                         ["Tomllib old", "Compare Tomllib"])
        self.assertEqual([e["id"] for e in filter_history(self.entries, versions=["3.10", "3.11"])],
                         ["Tomllib old", "Tomllib failed", "Compare Tomllib"])

    def test_vietnamese_search_handles_composed_decomposed_and_unaccented_input(self):
        question = "Đọc tệp bằng tomllib.load"
        for form in ("NFC", "NFD"):
            saved = entry(unicodedata.normalize(form, question), ["3.11"], ["answer"])
            for query in ("DOC TEP", unicodedata.normalize("NFD", "ĐỌC TỆP"), "đọc tệp"):
                with self.subTest(form=form, query=query):
                    self.assertEqual(filter_history([saved], query), [saved])
            self.assertEqual(filter_history([saved], "tomllib_load"), [])

    def test_comparison_filter_is_exact(self):
        entries = self.entries + [entry("Extra version", ["3.10", "3.11", "3.12"], ["out_of_scope"])]
        self.assertEqual([e["id"] for e in filter_history(entries, versions=[COMPARISON_FILTER])], ["Compare Tomllib"])

    def test_unversioned_and_out_of_scope_versions_are_selectable(self):
        self.assertEqual([e["id"] for e in filter_history(self.entries, versions=[UNSPECIFIED_VERSION_FILTER])],
                         ["Missing version"])
        self.assertEqual([e["id"] for e in filter_history(self.entries, versions=["3.12"])], ["Outside scope"])

    def test_status_uses_latest_records_not_earlier_failed_attempts(self):
        recovered = entry("Recovered", ["3.11"], ["answer"])
        self.assertEqual(filter_history([recovered], statuses=["error"]), [])
        self.assertEqual(filter_history([recovered], statuses=["answer"]), [recovered])

    def test_mixed_statuses_keep_the_whole_abc_context(self):
        mixed = self.entries[2]
        matches = filter_history([mixed], statuses=["error", "clarify"])
        self.assertEqual(matches, [mixed])
        self.assertEqual(len(matches[0]["records"]), 3)

    def test_mode_and_status_must_match_the_same_current_result(self):
        mixed = self.entries[2]
        self.assertEqual(filter_history(self.entries, modes=["C"]), [mixed])
        self.assertEqual(filter_history([mixed], modes=["A"], statuses=["error"]), [])
        self.assertEqual(filter_history([mixed], modes=["A", "C"], statuses=["error"]), [mixed])

    def test_run_id_lookup_takes_priority_over_question_text(self):
        saved = self.entries[0]
        saved["attempts"] = [{"run_id": "Compare Tomllib"}]
        self.assertEqual(filter_history(self.entries, "  Mã lượt · Compare Tomllib  "), [saved])
        self.assertEqual(filter_history(self.entries, "Compare Tomllib", versions=["3.11"]), [])

    def test_date_bounds_include_both_ends_and_skip_unknown_times_only_when_filtered(self):
        start, end = date(2026, 12, 3), date(2026, 12, 5)
        rows = [dict(row, created_at=stamp) for row, stamp in zip(self.entries, (
            "2026-12-02T23:59:59", "2026-12-03T00:00:00", "2026-12-05T23:59:59",
            "2026-12-06T00:00:00", "bad timestamp",
        ))]
        self.assertEqual(filter_history(rows, start_date=start, end_date=end), rows[1:3])
        self.assertEqual(filter_history(rows, start_date=start), rows[1:4])
        self.assertEqual(filter_history(rows, end_date=end), rows[:3])
        self.assertEqual(filter_history(rows), rows)

    def test_empty_filters_keep_order_and_no_match_returns_empty(self):
        self.assertEqual(filter_history(self.entries), self.entries)
        self.assertEqual(filter_history(self.entries, versions=["3.10"], statuses=["clarify"]), [])


@unittest.skipUnless(importlib.util.find_spec("streamlit"), "Streamlit chưa được cài")
class HistoryFilterUiTests(RetryFixture, unittest.TestCase):
    def setUp(self):
        super().setUp()
        log_patch = patch("src.ui.history_ui.APPLICATION_LOG", self.log)
        log_patch.start()
        self.addCleanup(log_patch.stop)

    def save(self, name, versions, status, *, created_at="2026-11-26T00:00:00+00:00"):
        append_jsonl(self.log, {"run_id": name, "question": name, "answer": "saved " + name,
                               "created_at": created_at, "requested_versions": versions,
                               "mode": "B", "status": status, "citations": []})

    def app(self):
        from streamlit.testing.v1 import AppTest
        app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=20).run()
        app.sidebar.radio[0].set_value("Lịch sử hỏi đáp").run()
        self.assertFalse(app.exception)
        return app

    def click(self, app, label):
        next(button for button in app.button if button.label == label).click().run()
        self.assertFalse(app.exception)

    def test_combined_filters_work_offline_and_leave_journal_unchanged(self):
        self.save("target 310 error", ["3.10"], "error")
        self.save("target 311 error", ["3.11"], "error")
        self.save("target 310 answer", ["3.10"], "answer")
        before = self.log.read_bytes()
        with patch("src.core.runtime.make_pipeline") as factory, patch("src.core.runtime.make_retriever") as index:
            app = self.app()
            app.text_input[0].input("TARGET").run()
            app.multiselect[0].set_value(["3.10"]).run()
            app.multiselect[1].set_value(["Lỗi xử lý"]).run()
            self.assertFalse(app.exception)
            self.assertEqual(len(app.selectbox[0].options), 1)
            self.assertIn("target 310 error", [t.value for t in app.text])
            factory.assert_not_called()
            index.assert_not_called()
        self.assertEqual(self.log.read_bytes(), before)

    def test_no_match_clears_previous_results_and_reset_restores_everything(self):
        self.save("old answer", ["3.10"], "answer")
        self.save("other error", ["3.11"], "error")
        app = self.app()
        app.text_input[0].input("old").run()
        app.multiselect[0].set_value(["3.10"]).run()
        app.multiselect[1].set_value(["Lỗi xử lý"]).run()
        app.multiselect[2].set_value(["C"]).run()
        self.assertFalse(app.text)
        self.assertFalse(app.selectbox)
        self.assertFalse(app.subheader)
        self.assertTrue(app.info)
        self.click(app, "Xóa bộ lọc")
        self.assertEqual(app.text_input[0].value, "")
        self.assertEqual([widget.value for widget in app.multiselect], [[], [], []])
        self.assertEqual(len(app.selectbox[0].options), 2)

    def test_pasting_a_run_id_opens_the_matching_old_attempt_offline(self):
        pipeline = self.initial([busy(), draft()])
        failed = pipeline.run("Câu hỏi đã thử lại", ["3.11"])
        recovered = pipeline.retry_generation(failed)
        self.save("Lượt hỏi khác", ["3.11"], "answer")
        before = self.log.read_bytes()
        with patch("src.core.runtime.make_pipeline") as factory, patch("src.core.runtime.make_retriever") as index:
            app = self.app()
            app.text_input[0].input(f"Mã lượt · {failed['run_id']}").run()
            self.assertFalse(app.exception)
            self.assertEqual(len(app.selectbox[0].options), 1)
            self.assertIn("Câu hỏi đã thử lại", [item.value for item in app.text])
            attempts = next(item for item in app.expander if item.label == "Các lần đã lưu của câu hỏi này")
            self.assertTrue(attempts.proto.expanded)
            self.assertTrue(app.selectbox[1].value.endswith(" · B · Lỗi xử lý"))
            self.assertEqual(sum("Khớp mã lượt tìm kiếm" in item.value for item in app.caption), 1)
            app.run()
            self.assertTrue(app.selectbox[1].value.endswith(" · B · Lỗi xử lý"))
            app.text_input[0].input(recovered["run_id"]).run()
            self.assertFalse(app.exception)
            self.assertTrue(app.selectbox[1].value.endswith(" · B · Có câu trả lời"))
            self.assertEqual(sum("Khớp mã lượt tìm kiếm" in item.value for item in app.caption), 1)
            factory.assert_not_called()
            index.assert_not_called()
        self.assertEqual(self.log.read_bytes(), before)

    def test_unaccented_search_displays_original_question(self):
        self.save("Đọc tệp TOML", ["3.11"], "answer")
        self.save("Ghi tệp TOML", ["3.11"], "answer")
        app = self.app()
        app.text_input[0].input("doc tep").run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.selectbox[0].options), 1)
        self.assertIn("Đọc tệp TOML", [t.value for t in app.text])

    def test_date_widgets_combine_with_filters_and_clear_invalid_ranges(self):
        self.save("before", ["3.11"], "answer", created_at="2026-12-02T23:59:59")
        self.save("target", ["3.11"], "answer", created_at="2026-12-03T23:59:59")
        self.save("wrong version", ["3.10"], "answer", created_at="2026-12-03T14:00:00")
        self.save("after", ["3.11"], "answer", created_at="2026-12-04T00:00:00")
        app = self.app()
        day = date(2026, 12, 3)
        app.date_input[0].set_value(day).run()
        app.date_input[1].set_value(day).run()
        app.multiselect[0].set_value(["3.11"]).run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.selectbox[0].options), 1)
        self.assertIn("target", [item.value for item in app.text])
        app.date_input[1].set_value(date(2026, 12, 2)).run()
        self.assertFalse(app.selectbox)
        self.assertFalse(app.get("download_button"))
        self.assertTrue(any("Ngày bắt đầu" in item.value for item in app.warning))
        self.click(app, "Xóa bộ lọc")
        self.assertEqual([widget.value for widget in app.date_input], [None, None])
        self.assertEqual(len(app.selectbox[0].options), 4)

    def test_comparison_unversioned_and_unknown_versions_are_visible(self):
        self.save("single", ["3.10"], "answer")
        self.save("comparison", ["3.10", "3.11"], "answer")
        self.save("missing", [], "clarify")
        self.save("outside", ["3.12"], "out_of_scope")
        app = self.app()
        self.assertIn("3.12", app.multiselect[0].options)
        for selection, question in ((COMPARISON_FILTER, "comparison"), (UNSPECIFIED_VERSION_FILTER, "missing"),
                                    ("3.12", "outside")):
            app.multiselect[0].set_value([selection]).run()
            self.assertFalse(app.exception)
            self.assertEqual(len(app.selectbox[0].options), 1)
            self.assertIn(question, [t.value for t in app.text])

    def test_successful_retry_clears_only_the_status_filter_and_shows_new_answer(self):
        failed = self.initial([busy(), draft()]).run("target question", ["3.11"])
        with patch("src.core.runtime.make_pipeline", side_effect=self.factory) as factory:
            app = self.app()
            app.text_input[0].input("target").run()
            app.multiselect[0].set_value(["3.11"]).run()
            app.multiselect[1].set_value(["Lỗi xử lý"]).run()
            app.multiselect[2].set_value(["B"]).run()
            self.click(app, "Thử lại tạo câu trả lời B")
            self.assertTrue(app.success)
            self.assertEqual(app.text_input[0].value, "target")
            self.assertEqual(app.multiselect[0].value, ["3.11"])
            self.assertEqual(app.multiselect[1].value, [])
            self.assertEqual(app.multiselect[2].value, ["B"])
            self.assertTrue(any("bỏ bộ lọc trạng thái" in info.value for info in app.info))
            self.assertEqual(self.entry()["records"][0]["generation_retry_of"], failed["run_id"])
            app.run()
            factory.assert_called_once()

    def test_failed_retry_keeps_error_filter_active(self):
        self.initial([busy(), busy()]).run("q", ["3.11"])
        with patch("src.core.runtime.make_pipeline", side_effect=self.factory):
            app = self.app()
            app.multiselect[1].set_value(["Lỗi xử lý"]).run()
            self.click(app, "Thử lại tạo câu trả lời B")
            self.assertTrue(app.warning)
            self.assertEqual(app.multiselect[1].value, ["Lỗi xử lý"])
            self.assertEqual(self.entry()["records"][0]["status"], "error")

    def test_a_remaining_c_error_keeps_filter_and_successful_b_visible(self):
        pipeline = self.initial([draft(), busy(), draft(), busy()])
        original = pipeline.run_paired("q", ["3.11"])
        with patch("src.core.runtime.make_pipeline", side_effect=self.factory):
            app = self.app()
            app.multiselect[1].set_value(["Lỗi xử lý"]).run()
            self.click(app, "Thử lại tạo câu trả lời B")
            self.assertEqual(app.multiselect[1].value, ["Lỗi xử lý"])
            self.assertEqual([h.value for h in app.subheader][:3], ["Cấu hình " + m for m in "ABC"])
            current = self.entry()["records"]
            self.assertEqual(current[0], original[0])
            self.assertEqual([r["status"] for r in current], ["answer", "answer", "error"])
            self.assertTrue(any(b.label == "Thử lại kiểm chứng C" for b in app.button))
