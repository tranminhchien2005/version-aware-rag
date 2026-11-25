"""Exercise complete Streamlit interactions with deterministic service responses."""
import importlib.util
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from src.common import ROOT, DataError, empty_usage, read_jsonl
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
                        Pipeline(self.index, self.client, CONFIG, self.log))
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
        self.assertEqual(len(self.app.get("link_button")), 6)
        self.assertEqual([c["purpose"] for c in self.client.calls], ["generate", "generate", "verify"])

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

    def test_permanent_verifier_failure_publishes_no_draft_or_retry_button(self):
        self.client.responses.extend([draft(), LLMError("unauthorized", code=401)])
        row = self.submit("q", mode="C")[0]
        self.assertEqual(row["status"], "error")
        self.assertFalse(row["claims"])
        self.assertFalse(row["citations"])
        self.assertFalse(any(b.label == "Thử lại kiểm chứng" for b in self.app.button))
        self.assertNotIn(draft()["claims"][0]["text"], [t.value for t in self.app.text])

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
