"""Streamlit search options with fixture passages and no network access."""
import importlib.util
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.core.common import ROOT, digest, read_jsonl
from src.retrieval.query_terms import QUERY_EXPANSION_CONFIG, VI_API_HINTS, VI_SPARSE
from src.core.runtime import INDEX_FILES, make_pipeline
from src.ui.search_mode import ADVANCED, STANDARD
from tests.fixtures import CONFIG, QueueClient, draft, retriever


@unittest.skipUnless(importlib.util.find_spec("streamlit"), "Streamlit unavailable")
class SearchModeTests(unittest.TestCase):
    def setUp(self):
        from streamlit.testing.v1 import AppTest
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.log = Path(temp.name) / "history.jsonl"
        self.config = dict(CONFIG, retrieval_query_expansion=VI_API_HINTS, test_cache_key=temp.name)
        self.available = self.enterContext(patch("src.ui.search_mode.advanced_available", return_value=True))
        self.enterContext(patch("src.core.common.load_config", return_value=self.config))
        self.enterContext(patch("src.retrieval.cloud_corpus.cloud_corpus_enabled", return_value=False))
        self.enterContext(patch("src.core.runtime.index_files", return_value=[ROOT / p for p in INDEX_FILES]))
        self.enterContext(patch("src.core.file_cache.cached_file_hash", return_value="fixture"))
        self.enterContext(patch("src.core.runtime.make_pipeline", side_effect=lambda **kw:
                                make_pipeline(log_path=self.log, **kw)))
        self.factory = self.enterContext(patch("src.core.runtime.make_retriever", return_value=retriever()))
        self.client = self.enterContext(patch("src.core.runtime.GeminiClient", return_value=QueueClient([draft()])))
        self.app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30).run()

    def submit(self, mode):
        app = self.app
        app.text_area[0].input("Tìm một hàm giúp mình")
        app.selectbox(key="requested_version").select("3.11")
        app.selectbox(key="search_mode").select(mode)
        app.button[0].click().run()
        self.assertFalse(app.exception)
        self.assertFalse(app.error, [error.value for error in app.error])

    def test_advanced_record_matches_retriever_and_history_prefill(self):
        self.assertEqual(self.app.selectbox(key="search_mode").value, STANDARD)
        self.submit(ADVANCED)
        record, = read_jsonl(self.log)
        self.assertEqual(record["config"][QUERY_EXPANSION_CONFIG], VI_SPARSE)
        self.assertEqual(record["config_version"], digest(record["config"]))
        self.assertEqual(record["config"], self.factory.call_args.args[0])
        self.assertEqual(self.config[QUERY_EXPANSION_CONFIG], VI_API_HINTS)
        with patch("src.ui.history_ui.APPLICATION_LOG", self.log):
            self.app.radio(key="app_view").set_value("Lịch sử hỏi đáp").run()
            next(b for b in self.app.button if b.label == "Đưa câu hỏi vào biểu mẫu").click().run()
        self.assertFalse(self.app.exception)
        self.assertEqual(self.app.selectbox(key="search_mode").value, ADVANCED)
        self.client.assert_called_once()

    def test_sources_switches_cache_and_does_not_call_service(self):
        self.app.radio(key="app_view").set_value("Tra cứu nguồn").run()
        for mode in [STANDARD, ADVANCED, STANDARD]:
            self.submit(mode)
            self.assertEqual(self.app.session_state["source_lookup"]["search_mode"], mode)
        self.assertEqual([c.args[0][QUERY_EXPANSION_CONFIG] for c in self.factory.call_args_list],
                         [VI_API_HINTS, VI_SPARSE])
        self.client.assert_not_called()

    def test_missing_model_keeps_standard_available(self):
        self.available.return_value = False
        self.app.run()
        field = self.app.selectbox(key="search_mode")
        self.assertTrue(field.disabled)
        self.assertEqual(field.value, STANDARD)
        self.assertTrue(any("src.retrieval.vi_accents" in c.value for c in self.app.caption))
        self.factory.assert_not_called()
