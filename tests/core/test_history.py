"""History survives new app sessions and reads partial logs without API calls."""
import copy
from contextlib import redirect_stdout
import importlib.util
import io
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from src.core.common import ROOT, DataError, empty_usage
from src.core.history import load_history
from src.generation.llm_client import LLMError
from src.core.pipeline import Pipeline
from tests.fixtures import CONFIG, QueueClient, draft, retriever, verification, verdict


class HistoryFixture:
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.log = Path(temporary.name) / "application.jsonl"

    def pipeline(self, responses, interaction=None):
        return Pipeline(retriever(), QueueClient(responses), CONFIG, self.log, interaction_id=interaction)

    def append(self, record):
        with self.log.open("ab") as stream:
            stream.write(json.dumps(record).encode() + b"\n")


class HistoryTests(HistoryFixture, unittest.TestCase):
    def test_cli_compare_keeps_each_submission_in_one_history_entry(self):
        from scripts.release import ask

        def factory(**kwargs):
            return Pipeline(None, None, CONFIG, self.log, **kwargs)

        outputs = []
        with patch.object(ask, "make_pipeline", side_effect=factory), patch.object(
                sys, "argv", ["ask", "same question", "--compare"]):
            for _ in range(2):
                with redirect_stdout(io.StringIO()) as stream:
                    ask.main()
                outputs.append(json.loads(stream.getvalue()))

        entries = load_history(self.log)["entries"]
        self.assertEqual(len(entries), 2)
        for entry, records in zip(entries, reversed(outputs)):
            self.assertEqual([r["mode"] for r in records], list("ABC"))
            self.assertEqual(entry["records"], records)
            self.assertEqual(records[2]["paired_b_run_id"], records[1]["run_id"])

    def test_new_interactions_group_abc_and_repeated_questions_stay_separate(self):
        pipeline = self.pipeline([draft(), draft(), verification(verdict())], "first")
        first = pipeline.run_paired("same question", ["3.11"])
        second = self.pipeline([draft()], "second").run("same question", ["3.11"])
        entries = load_history(self.log)["entries"]
        self.assertEqual(len(entries), 2)
        self.assertEqual(entries[0]["records"], [second])
        self.assertEqual(entries[1]["records"], first)
        self.assertTrue(all(r["interaction_id"] == "first" for r in first))

    def test_legacy_logs_only_group_explicit_b_c_pairs(self):
        rows = self.pipeline([draft(), draft(), verification(verdict())]).run_paired("same", ["3.11"])
        entries = load_history(self.log)["entries"]
        self.assertEqual(len(entries), 2)
        self.assertEqual(entries[0]["records"], rows[1:])
        self.assertEqual(entries[1]["records"], rows[:1])

    def test_legacy_mode_recovery_uses_only_completed_steps(self):
        pipeline = self.pipeline([draft(), verification(verdict())], "legacy")
        b, c = pipeline.run_verified("q", ["3.11"])
        self.log.unlink()
        for row in (b, c):
            row.pop("requested_mode")
            self.append(row)
            entry, = load_history(self.log)["entries"]
            self.assertEqual(entry["requested_mode"], row["mode"])
            self.assertFalse(entry["pending_verification"])

    def test_same_interaction_id_never_merges_different_questions(self):
        pipeline = self.pipeline([draft(), draft()], "same-id")
        pipeline.run("first question", ["3.11"])
        pipeline.run("second question", ["3.11"])
        self.assertEqual(len(load_history(self.log)["entries"]), 2)

    def test_saved_answer_can_be_read_by_a_new_python_process(self):
        record = self.pipeline([draft()]).run("saved across processes", ["3.11"])
        code = ("import json,sys; from src.core.history import load_history; "
                "r=load_history(sys.argv[1])['entries'][0]['records'][0]; "
                "print(json.dumps({k:r[k] for k in ('question','answer','citations')}))")
        child = subprocess.run([sys.executable, "-c", code, str(self.log)], cwd=ROOT,
                               capture_output=True, encoding="utf-8", timeout=15, check=True)
        self.assertEqual(json.loads(child.stdout), {k: record[k] for k in ("question", "answer", "citations")})

    def test_generation_and_verifier_retries_keep_lineage_and_latest_records(self):
        error = LLMError("busy", dict(empty_usage(), calls=1, usage_complete=False), code=503, retryable=True)
        pipeline = self.pipeline([error, draft(), error, verification(verdict())], "retry")
        failed = pipeline.run("q", ["3.11"])
        # Retries happen in a fresh pipeline after the original UI request ended.
        next_pipeline = Pipeline(None, pipeline._client, CONFIG, self.log)
        b = next_pipeline.retry_generation(failed)
        failed_c = next_pipeline.verify_b(b)
        c = next_pipeline.verify_b(b, previous_c=failed_c)
        entry = load_history(self.log)["entries"][0]
        self.assertEqual(entry["records"], [b, c])
        self.assertEqual(len(entry["attempts"]), 4)
        self.assertEqual(b["interaction_id"], "retry")
        self.assertFalse(entry["pending_verification"])

    def test_partial_b_retry_does_not_pair_new_b_with_old_c(self):
        error = LLMError("busy", code=503, retryable=True)
        pipeline = self.pipeline([error, draft()], "partial")
        old_b = pipeline.run("q", ["3.11"])
        old_c = pipeline.verify_b(old_b)
        new_b = pipeline.retry_generation(old_b)
        entry = load_history(self.log)["entries"][0]
        self.assertEqual(entry["records"], [new_b])
        self.assertTrue(entry["pending_verification"])
        self.assertIn(old_c, entry["attempts"])

    def test_legacy_retry_ids_reconnect_attempts_without_interaction_id(self):
        pipeline = self.pipeline([LLMError("busy", code=503, retryable=True), draft()])
        old = pipeline.run("q", ["3.11"])
        new = pipeline.retry_generation(old)
        entry = load_history(self.log)["entries"][0]
        self.assertEqual(entry["records"], [new])
        self.assertEqual(entry["attempts"], [old, new])

    def test_missing_file_and_read_error(self):
        self.assertEqual(load_history(self.log)["entries"], [])
        with patch.object(Path, "open", side_effect=PermissionError):
            with self.assertRaisesRegex(DataError, "Không đọc được lịch sử"):
                load_history(self.log)

    def test_malformed_rows_and_truncated_tail_do_not_hide_valid_records(self):
        valid = self.pipeline([draft()]).run("q", ["3.11"])
        with self.log.open("ab") as stream:
            stream.write(b'not-json\n[]\n{"run_id":"incomplete"}\n\xff\n{"unfinished":')
        history = load_history(self.log)
        self.assertEqual(history["skipped_lines"], 5)
        self.assertEqual(history["entries"][0]["records"], [valid])

    def test_new_result_after_interrupted_utf8_tail_is_written_on_its_own_line(self):
        partial = b'\xff{"unfinished":'
        self.log.write_bytes(partial)
        saved = self.pipeline([draft()]).run("new result after restart", ["3.11"])
        history = load_history(self.log)
        self.assertEqual(history["skipped_lines"], 1)
        self.assertEqual(history["entries"][0]["records"], [saved])
        self.assertTrue(self.log.read_bytes().startswith(partial + b"\n"))

    def test_complete_record_without_final_newline_is_preserved_when_appending(self):
        old = self.pipeline([draft()]).run("old question", ["3.11"])
        self.log.write_bytes(self.log.read_bytes().rstrip(b"\r\n"))
        new = self.pipeline([draft()]).run("new question", ["3.11"])
        history = load_history(self.log)
        self.assertEqual(history["skipped_lines"], 0)
        self.assertEqual([e["records"][0] for e in history["entries"]], [new, old])

    def test_invalid_optional_metadata_and_unsafe_links_are_skipped(self):
        record = self.pipeline([draft()]).run("q", ["3.11"])
        for key in ("config_version", "interaction_id", "paired_b_run_id"):
            self.append(dict(record, **{key: {"malformed": True}}))
        bad_url = copy.deepcopy(record)
        bad_url["citations"][0]["url"] = "javascript:synthetic"
        self.append(bad_url)
        history = load_history(self.log)
        self.assertEqual(history["skipped_lines"], 4)
        self.assertEqual(len(history["entries"]), 1)

    def test_duplicate_ids_and_tail_limit_are_handled_without_rewriting_log(self):
        first = self.pipeline([draft()]).run("first", ["3.11"])
        self.append(first)
        last = self.pipeline([draft()]).run("last", ["3.11"])
        content = self.log.read_bytes()
        full = load_history(self.log)
        self.assertEqual(full["skipped_lines"], 1)
        self.assertEqual(len(full["entries"]), 2)
        tail = load_history(self.log, limit=1)
        self.assertEqual(tail["older_records"], 2)
        self.assertEqual(tail["entries"][0]["records"], [last])
        self.assertEqual(self.log.read_bytes(), content)

    def test_credentials_are_redacted_on_read_even_for_old_logs(self):
        self.pipeline([draft()]).run("synthetic-history-secret", ["3.11"])
        with patch.dict(os.environ, {"GEMINI_API_KEY": "synthetic-history-secret"}):
            content = json.dumps(load_history(self.log))
        self.assertNotIn("synthetic-history-secret", content)
        self.assertIn("[REDACTED]", content)


@unittest.skipUnless(importlib.util.find_spec("streamlit"), "Streamlit chưa được cài")
class HistoryUiTests(HistoryFixture, unittest.TestCase):
    def new_app(self):
        from streamlit.testing.v1 import AppTest
        app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=20).run()
        app.sidebar.radio[0].set_value("Lịch sử hỏi đáp").run()
        self.assertFalse(app.exception)
        return app

    def setUp(self):
        super().setUp()
        log_patch = patch("src.ui.history_ui.APPLICATION_LOG", self.log)
        log_patch.start()
        self.addCleanup(log_patch.stop)

    def test_restart_reads_saved_answers_sources_and_abc_without_network(self):
        pipeline = self.pipeline([draft(), draft(), verification(verdict())], "saved")
        expected = pipeline.run_paired("saved question", ["3.11"])
        before = self.log.read_bytes()
        connect = socket.socket.connect
        external = []

        def offline_connect(sock, address):
            if isinstance(address, tuple) and address[0] not in ("127.0.0.1", "::1", "localhost"):
                external.append(address)
                raise AssertionError("History must be offline")
            return connect(sock, address)

        with patch("src.core.runtime.make_pipeline") as factory, patch("src.core.runtime.make_retriever") as index, patch.object(
                socket.socket, "connect", offline_connect):
            app = self.new_app()
            self.assertEqual(len(app.selectbox[0].options), 1)
            self.assertEqual([h.value for h in app.subheader], ["Cấu hình " + m for m in "ABC"])
            for record in expected:
                self.assertIn(record["answer"], [t.value for t in app.text])
                self.assertIn(record["citations"][0]["text"], [t.value for t in app.text])
            self.assertEqual(len(app.get("link_button")), 3)
            del app
            restarted = self.new_app()
            self.assertIn("saved question", [t.value for t in restarted.text])
            factory.assert_not_called()
            index.assert_not_called()
            self.assertEqual(external, [])
        self.assertEqual(self.log.read_bytes(), before)

    def test_a_question_submitted_in_ui_appears_after_a_new_app_session(self):
        from streamlit.testing.v1 import AppTest
        client = QueueClient([draft(), draft(), verification(verdict())])

        def factory(**kwargs):
            return Pipeline(retriever(), client, CONFIG, self.log, interaction_id=kwargs.get("interaction_id"))

        with patch("src.core.runtime.make_pipeline", side_effect=factory):
            app = AppTest.from_file(str(ROOT / "app.py")).run()
            app.text_area[0].input("persisted through the UI")
            app.selectbox[0].select("3.11")
            app.checkbox[0].check()
            app.button[0].click().run()
            self.assertFalse(app.exception)
        restarted = self.new_app()
        self.assertEqual(len(restarted.selectbox[0].options), 1)
        self.assertIn("persisted through the UI", [t.value for t in restarted.text])
        self.assertEqual(len(restarted.subheader), 3)

    def test_failed_answer_reopens_saved_sources_without_services_and_ignores_invalid_rows(self):
        record = self.pipeline([LLMError("busy", code=503, retryable=True)]).run("saved failure", ["3.11"])
        passage, = record["evidence"]
        # Older journals can contain incomplete evidence metadata while the answer is readable.
        invalid = dict(passage, chunk_id="wrong-page", url="https://docs.python.org/3.10/library/math.html")
        record["evidence"].extend([None, invalid, passage])
        self.log.write_text(json.dumps(record) + "\n", encoding="utf-8")
        before = self.log.read_bytes()
        with patch("src.core.runtime.make_pipeline") as factory, patch("src.core.runtime.make_retriever") as index:
            reopened = self.new_app()
            self.assertIn("saved failure", [item.value for item in reopened.text])
            self.assertIn(passage["text"], [item.value for item in reopened.text])
            self.assertEqual([link.proto.url for link in reopened.get("link_button")], [passage["url"]])
            factory.assert_not_called()
            index.assert_not_called()
        self.assertEqual(self.log.read_bytes(), before)

    def test_search_clears_stale_results_and_prefill_requires_explicit_submission(self):
        self.pipeline([draft()], "one").run("find first question", ["3.11"])
        self.pipeline([draft()], "two").run("second question", ["3.11"])
        with patch("src.core.runtime.make_pipeline") as factory:
            app = self.new_app()
            app.text_input[0].input("find FIRST").run()
            self.assertEqual(len(app.selectbox[0].options), 1)
            self.assertIn("find first question", [t.value for t in app.text])
            app.text_input[0].input("no match").run()
            self.assertFalse(app.text)
            self.assertFalse(app.selectbox)
            app.text_input[0].input("find FIRST").run()
            next(button for button in app.button if button.label == "Đưa câu hỏi vào biểu mẫu").click().run()
            self.assertFalse(app.exception)
            self.assertEqual(app.sidebar.radio[0].value, "Hỏi đáp tài liệu")
            self.assertEqual(app.text_area[0].value, "find first question")
            self.assertEqual(app.selectbox[0].value, "3.11")
            self.assertFalse(app.subheader)
            factory.assert_not_called()

    def test_reopening_verified_question_selects_c_without_submitting(self):
        self.pipeline([draft(), verification(verdict())], "saved-c").run("q", ["3.11"], "C")
        with patch("src.core.runtime.make_pipeline") as factory:
            app = self.new_app()
            next(button for button in app.button if button.label == "Đưa câu hỏi vào biểu mẫu").click().run()
            self.assertFalse(app.exception)
            self.assertEqual(app.selectbox[1].value, "C — Lọc và kiểm chứng")
            self.assertFalse(app.checkbox[0].value)
            factory.assert_not_called()

    def test_empty_corrupt_and_unreadable_history_do_not_crash_or_show_old_answers(self):
        app = self.new_app()
        self.assertTrue(app.info)
        self.pipeline([draft()]).run("q", ["3.11"])
        with self.log.open("ab") as stream:
            stream.write(b'{"partial":')
        app.run()
        self.assertFalse(app.exception)
        self.assertTrue(app.warning)
        self.assertTrue(app.subheader)
        with patch("src.ui.history_ui.load_history", side_effect=DataError("Không đọc được lịch sử")):
            app.run()
            self.assertFalse(app.exception)
            self.assertTrue(app.error)
            self.assertFalse(app.subheader)

    def test_partial_retry_shows_new_b_and_keeps_old_c_available_in_attempt_history(self):
        pipeline = self.pipeline([LLMError("busy B", code=503, retryable=True), draft()], "partial-ui")
        old_b = pipeline.run("q", ["3.11"])
        old_c = pipeline.verify_b(old_b)
        new_b = pipeline.retry_generation(old_b)
        app = self.new_app()
        self.assertTrue(any("Bản B mới" in item.value for item in app.warning))
        self.assertEqual(app.subheader[0].value, "Cấu hình B")
        self.assertIn(new_b["answer"], [item.value for item in app.text])
        old_choice = next(choice for choice in app.selectbox[1].options if " · C · " in choice)
        app.selectbox[1].select(old_choice).run()
        self.assertFalse(app.exception)
        self.assertEqual(app.subheader[-1].value, "Cấu hình C")
        self.assertIn(old_c["answer"], [item.value for item in app.text])
