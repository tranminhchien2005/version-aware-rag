"""Exercise the packaged research evidence through Streamlit, without a network."""
import importlib.util
import json
import socket
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from src.core.common import ROOT


@unittest.skipUnless(importlib.util.find_spec("streamlit"), "Streamlit chưa được cài")
class ScoredReplayTests(unittest.TestCase):
    def setUp(self):
        from streamlit.testing.v1 import AppTest

        self.page = AppTest.from_file(str(ROOT / "pages/2_Ket_qua_thuc_nghiem.py"), default_timeout=20)

    def test_research_links_and_experiment_scores(self):
        from streamlit.testing.v1 import AppTest

        app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=20).run()
        self.assertFalse(app.exception)
        self.assertEqual(app.sidebar.radio(key="app_view").label, "Chức năng chính")
        self.assertEqual([link.proto.label for link in app.get("page_link")],
                         ["Nhật ký demo", "Kết quả thực nghiệm"])
        page = app.switch_page("pages/2_Ket_qua_thuc_nghiem.py").run()
        self.assertFalse(page.exception)
        self.assertEqual([tab.label for tab in page.tabs],
                         ["P1.4 · 48 câu", "P0 · 24 câu", "Phát lại từng câu · 24/11"])
        self.assertEqual([metric.value for metric in page.metric],
                         ["31/48", "37/48", "37/48", "14/20", "15/20", "14/20"])
        self.assertTrue(any("Trần Minh Chiến chấm 144 lượt" in c.value for c in page.caption))
        self.assertEqual(page.table[0].value["C"].tolist(), [37, 1, 7, 2, 1, 0])
        self.assertEqual(len(page.dataframe[0].value), 48)
        page.radio[0].set_value("15/12 · Đã duyệt").run()
        self.assertTrue(any("Trần Minh Chiến duyệt kết quả theo lô" in c.value for c in page.caption))
        self.assertFalse(page.exception)
        self.assertEqual([metric.value for metric in page.metric],
                         ["30/48", "33/48", "31/48", "14/20", "15/20", "14/20"])

    def test_demo_explains_verification_and_keeps_raw_record(self):
        from streamlit.testing.v1 import AppTest

        demo = AppTest.from_file(str(ROOT / "pages/1_Nhat_ky_demo.py"), default_timeout=20).run()
        self.assertFalse(demo.exception)
        demo.radio[0].set_value("C").run()
        self.assertFalse(demo.exception)
        self.assertIn("Có căn cứ", demo.expander[0].label)
        self.assertTrue(any(e.label == "Mã lượt và dữ liệu gốc" for e in demo.expander))
        self.assertTrue(any(c.value.startswith("Mã lượt B") for c in demo.caption))

    def test_all_questions_replay_their_recorded_answers_offline(self):
        with ZipFile(ROOT / "results/experiments/test24_gemini_scored_20261124.zip") as archive:
            runs = [json.loads(line) for line in archive.read("runs.jsonl").splitlines()]
            scores = {r["run_id"]: r for r in map(json.loads, archive.read("review_final.jsonl").splitlines())}
        connect = socket.socket.connect
        external = []

        def local_connect(sock, address):
            if sock.family in (socket.AF_INET, socket.AF_INET6) and address[0] not in ("127.0.0.1", "::1"):
                external.append(address)
                raise AssertionError("External connection during offline replay")
            return connect(sock, address)

        with patch.object(socket.socket, "connect", local_connect):
            page = self.page.run()
            self.assertFalse(page.exception)
            self.assertEqual(page.selectbox[0].value, "test05")
            self.assertIn("Bản nháp thiếu Python 3.10", [item.value for item in page.warning])
            ids = page.selectbox[0].options
            self.assertEqual(len(ids), 24)
            for qid in ids:
                with self.subTest(qid=qid):
                    page.selectbox[0].select(qid).run()
                    self.assertFalse(page.exception)
                    records = [r for r in runs if r["question_id"] == qid]
                    texts = [item.value for item in page.text]
                    captions = [item.value for item in page.caption]
                    for r in records:
                        self.assertIn(r["answer"], texts)
                        self.assertIn("Mã lượt · " + r["run_id"], captions)
                    self.assertIn("Bản B đã dùng · " + next(r["run_id"] for r in records if r["mode"] == "B"), captions)
                    correct = sum(scores[r["run_id"]]["answer_correct"] is True for r in records)
                    self.assertEqual(len(page.success), correct)
            self.assertEqual(external, [])

    def test_missing_or_mismatched_archive_explained_in_ui(self):
        from pathlib import Path

        real_read = Path.read_bytes
        for result in [None, b"unapproved snapshot"]:
            def read(path):
                if path.name == "test24_gemini_scored_20261124.zip":
                    if result is None:
                        raise FileNotFoundError(path.name)
                    return result
                return real_read(path)

            with self.subTest(result=result), patch.object(Path, "read_bytes", read):
                page = self.page.run()
                self.assertFalse(page.exception)
                self.assertEqual(len(page.error), 1)
                self.assertFalse(page.selectbox)
