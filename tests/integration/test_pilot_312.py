import importlib.util
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.core.common import DataError, PILOT_ROOT, PILOT_VERSIONS, ROOT, read_jsonl
from src.core.history import filter_history
from src.core.runtime import make_pipeline
from src.core.version_policy import prepare, validate_chunk
from tests.fixtures import CONFIG, QueueClient, chunk, draft, retriever, verdict, verification


def source(version):
    return dict(chunk(version, version), module="math",
                url=f"https://docs.python.org/{version}/library/math.html#math.sqrt")


class PilotTests(unittest.TestCase):
    def test_version_policy_is_opt_in(self):
        self.assertEqual(prepare("Python 3.12", [], "B")["status"], "out_of_scope")
        self.assertEqual(prepare("Python 3.12", [], "B", pilot=True)["versions"], ["3.12"])
        for q, versions, status in [
            ("Python 3.12 và 3.13", [], "out_of_scope"),
            ("Python 3.12", ["3.10"], "clarify"),
            ("Python 3.10, 3.11 và 3.12", [], "clarify"),
            ("so sánh", list(PILOT_VERSIONS), "clarify"),
            ("Python 3.12.1 và 3.10", ["3.10", "3.12"], "ready"),
        ]:
            self.assertEqual(prepare(q, versions, "C", pilot=True)["status"], status)

    def test_version_masks_do_not_leak_other_versions(self):
        config = dict(CONFIG, supported_versions=list(PILOT_VERSIONS), pilot_312=True,
                      retrieval_ranking="api_anchor_context")
        rt = retriever([source(v) for v in PILOT_VERSIONS], config=config)
        for versions in [["3.12"], ["3.10", "3.12"], ["3.11", "3.12"], ["3.10", "3.11"]]:
            for mode in "BC":
                self.assertEqual({c["source_version"] for c in rt.search("math.sqrt", versions, mode)},
                                 set(versions))
        self.assertEqual(rt.search("unknown.method", ["3.12"], "B"), [])

    def test_only_pilot_pages_allowed(self):
        item = source("3.12")
        validate_chunk(item)
        for bad in (dict(module="random"), dict(url=item["url"].replace("3.12", "3.11")),
                    dict(evidence_role="history_note")):
            with self.assertRaises(DataError):
                validate_chunk(dict(item, **bad))

    def test_pair_history_filter(self):
        entries = [dict(versions=["3.10", "3.12"], records=[]), dict(versions=["3.12"], records=[])]
        self.assertEqual(filter_history(entries, versions=["So sánh 3.10 và 3.12"]), entries[:1])


@unittest.skipUnless(importlib.util.find_spec("streamlit") and all(
    (PILOT_ROOT / path).is_file() for path in ("checks.json", "snapshot.json", "config.json",
                                               "data/corpus/chunks.jsonl", "data/corpus/index/meta.json", "data/corpus/index/vectors.npy")),
                     "Requires Streamlit and the local pilot index")
class PilotAppTests(unittest.TestCase):
    def test_qa_verified_then_history_and_rollback(self):
        from streamlit.testing.v1 import AppTest
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "log.jsonl"
            client = QueueClient([draft("3.12", "3.12"), verification(verdict(eid="3.12"))])
            with (patch("src.core.runtime.make_pipeline", side_effect=lambda **kw: make_pipeline(log_path=path, **kw)),
                  patch("src.ui.history_ui.APPLICATION_LOG", path),
                  patch("src.core.runtime.make_retriever") as factory,
                  patch("src.core.runtime.GeminiClient", return_value=client),
                  patch("src.core.file_cache.cached_file_hash", return_value=td)):
                factory.return_value = retriever([source("3.12")], config=dict(
                    CONFIG, supported_versions=list(PILOT_VERSIONS), pilot_312=True))
                app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30).run()
                app.toggle(key="pilot_312").set_value(True).run()
                if any(toggle.key == "small_312" for toggle in app.toggle):
                    app.toggle(key="small_312").set_value(True).run()
                app.text_area[0].input("Python 3.12 tính căn bậc hai thế nào?")
                app.selectbox(key="requested_version").select("3.12")
                app.selectbox(key="answer_mode").select("C — Lọc và kiểm chứng")
                app.button[0].click().run()
                self.assertFalse(app.exception)
                self.assertEqual(factory.call_args.kwargs["root"], PILOT_ROOT)
                b, c = read_jsonl(path)
                self.assertEqual(c["status"], "answer")
                self.assertEqual(b["evidence"], c["evidence"])
                self.assertEqual(c["citations"][0]["source_version"], "3.12")
                app.radio(key="app_view").set_value("Lịch sử hỏi đáp").run()
                next(btn for btn in app.button if btn.label == "Đưa câu hỏi vào biểu mẫu").click().run()
                self.assertFalse(app.exception)
                self.assertTrue(app.toggle(key="pilot_312").value)
                self.assertEqual(app.selectbox(key="requested_version").value, "3.12")
                app.toggle(key="pilot_312").set_value(False).run()
                self.assertNotIn("3.12", app.selectbox(key="requested_version").options)
                self.assertEqual(len(client.calls), 2)
