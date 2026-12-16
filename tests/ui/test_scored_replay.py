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
