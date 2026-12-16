from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from scripts.build.build_compatibility_sources import build_snapshot
from src.compatibility.api_compare_312 import BASELINE_MARKERS, COMPARISON_APIS, compare_api_312
from src.core.common import ROOT, DataError
from src.compatibility.qa_compare_312 import answer_comparison, comparison_topic, lookup_comparison
from tests.fixtures import QueueClient, draft, verification, verdict
from tests.compatibility.test_compatibility_explain import make_pages


class Python312ComparisonTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        self.old = root / "3.11.json"
        self.new = root / "3.12.json"
        self.older = build_snapshot(self.old, version="3.11", get_page=make_pages(BASELINE_MARKERS).__getitem__)
        self.newer = build_snapshot(self.new, get_page=make_pages().__getitem__)

    def compare(self, symbol):
        return compare_api_312(symbol, old_path=self.old, new_path=self.new)

    def test_all_topics_keep_the_old_and_new_sources_in_their_own_columns(self):
        self.assertEqual(len(COMPARISON_APIS), 10)
        for symbol in COMPARISON_APIS:
            with self.subTest(symbol=symbol):
                output = self.compare(symbol)
                self.assertEqual(output["symbol"], symbol)
                self.assertEqual({version: row["source_version"] for version, row in output["sources"].items()},
                                 {"3.11": "3.11", "3.12": "3.12"})
                self.assertEqual(output["snapshots"],
                                 {"3.11": self.older["snapshot_id"], "3.12": self.newer["snapshot_id"]})
                self.assertTrue(all(row["source_version"] == "3.12" for row in output["references"]))
        finder = self.compare("importlib.abc.Finder")
        self.assertIn("đã bị gỡ", finder["summary"])
        self.assertEqual([row["url"].split("#")[1] for row in finder["references"]],
                         ["importlib.abc.MetaPathFinder", "importlib.abc.PathEntryFinder"])
        config = self.compare("configparser.SafeConfigParser")
        self.assertIn("/whatsnew/3.11.html#", config["sources"]["3.11"]["url"])
        self.assertIn("safec", config["sources"]["3.11"]["text"].casefold())

    def test_unsupported_topic_does_not_touch_the_snapshots_and_wrong_version_is_rejected(self):
        missing = self.old.with_name("missing.json")
        with self.assertRaisesRegex(DataError, "chưa nằm trong danh mục"):
            compare_api_312("pathlib.Path.unknown", old_path=missing, new_path=missing)
        with self.assertRaisesRegex(DataError, "thiếu mục hoặc đã thay đổi"):
            compare_api_312("random.randrange()", old_path=self.new, new_path=self.new)

    def test_api_comparison_screen_loads_only_the_selected_pair(self):
        from streamlit.testing.v1 import AppTest

        app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=15).run()
        app.sidebar.radio[0].set_value("So sánh API").run()
        with (patch("src.ui.api_compare_ui.compare_api") as original,
              patch("src.ui.api_compare_ui.compare_api_312", side_effect=self.compare) as compare):
            app.selectbox[0].set_value("3.11 và 3.12").run()
            compare.assert_not_called()
            app.selectbox[1].set_value("random.randrange")
            app.button[0].click().run()
            compare.assert_called_once_with("random.randrange")
            original.assert_not_called()
            self.assertIn("TypeError", app.info[0].value)
            self.assertEqual([item.value for item in app.subheader], ["random.randrange", "Python 3.11", "Python 3.12"])
            app.selectbox[0].set_value("3.10 và 3.11").run()
            self.assertNotIn("Python 3.12", [item.value for item in app.subheader])
            self.assertFalse(app.exception)

    def test_question_routing_does_not_load_sources_for_outside_or_ambiguous_queries(self):
        with patch("src.compatibility.qa_compare_312.compare_api_312", side_effect=self.compare) as compare:
            cases = (("Path.glob(case_sensitive=False) ở Python 3.11 và 3.12?", "pathlib.Path.glob"),
                     ("10.0 trong randrange thay đổi ra sao?", "random.randrange"),
                     ("SafeConfigParser dùng được trên 3.11 và 3.12 không?", "configparser.SafeConfigParser"))
            for question, symbol in cases:
                self.assertEqual(lookup_comparison(question)["symbol"], symbol)
            self.assertEqual(comparison_topic("glob('*.py', case_sensitive=True) được thêm khi nào?"),
                             "pathlib.Path.glob")
            for question in ("Path.walk khác gì?", "Path.glob và random.randrange thay đổi ra sao?",
                             "Trong 3.11 và 3.13, Path.glob thế nào?", "Python 3.10: SafeConfigParser?"):
                with self.subTest(question=question), self.assertRaises(DataError):
                    lookup_comparison(question)
            self.assertEqual(compare.call_count, len(cases))

    def test_comparison_routes_all_catalog_topics_and_unambiguous_descriptions(self):
        for symbol in COMPARISON_APIS:
            with self.subTest(symbol=symbol):
                self.assertEqual(comparison_topic(f"Nâng cấp Python 3.12 thì {symbol} đổi thế nào?"), symbol)
        cases = (
            ("Tìm tệp theo mẫu trong thư mục con, có phân biệt hoa thường không?", "pathlib.Path.rglob"),
            ("Tìm tệp theo mẫu không đệ quy thì sao?", "pathlib.Path.glob"),
            ("Chọn số nguyên ngẫu nhiên trong một khoảng có giới hạn kiểu gì?", "random.randrange"),
            ("Lớp cấu hình INI tên cũ có chữ Safe còn dùng được không?", "configparser.SafeConfigParser"),
            ("Thư viện bất đồng bộ có dấu kết thúc tin nhắn thay bằng gì?", "asynchat"),
            ("Mô đun vòng lặp socket bất đồng bộ thay bằng gì?", "asyncore"),
            ("Nâng lên Python 3.12 thì thay imp.find_module bằng gì?", "imp"),
            ("Mô-đun import cổ điển trước importlib thay bằng gì?", "imp"),
            ("from importlib.abc import Finder còn chạy không?", "importlib.abc.Finder"),
            ("Lớp cơ sở tìm mô-đun trong importlib.abc thay bằng gì?", "importlib.abc.Finder"),
            ("Tìm mô-đun bằng thuật toán cổ điển của pkgutil thì thay lớp nào?", "pkgutil.ImpImporter"),
            ("Loader kiểu cũ của pkgutil để nạp mã nguồn thì thay bằng gì?", "pkgutil.ImpLoader"),
        )
        for question, symbol in cases:
            with self.subTest(question=question):
                self.assertEqual(comparison_topic(question), symbol)
        for question in ("Tìm và nạp mô-đun kiểu cũ của pkgutil bằng gì?",
                         "glob.glob có tìm tệp theo mẫu trong thư mục con không?",
                         "random.randint lấy số nguyên ngẫu nhiên trong khoảng thế nào?"):
            with self.subTest(question=question), self.assertRaises(DataError):
                comparison_topic(question)

    def test_missing_or_mixed_version_claims_do_not_reach_verification(self):
        data = self.compare("random.randrange")
        old_id, new_id = [row["chunk_id"] for row in data["sources"].values()]
        older = draft(old_id, "3.11")["claims"][0]
        newer = draft(new_id, "3.12")["claims"][0]
        for claims in ([older], [newer], [older, dict(newer, evidence_ids=[old_id])],
                       [older, dict(newer, evidence_ids=[new_id, old_id])],
                       [dict(newer, applies_to=["3.11", "3.12"], evidence_ids=[old_id, new_id])]):
            client = QueueClient([{"status": "answer", "claims": claims}])
            self.assertEqual(answer_comparison("randrange(10.0)?", data, client), [])
            self.assertEqual([call["purpose"] for call in client.calls], ["generate"])

    def test_verified_answer_retains_version_citations_and_rejects_failed_coverage(self):
        data = self.compare("configparser.SafeConfigParser")
        old_id, new_id = [row["chunk_id"] for row in data["sources"].values()]
        model = {"status": "answer", "claims": draft(old_id, "3.11")["claims"] + draft(new_id, "3.12")["claims"]}
        old = verdict(eid=old_id)
        new = verdict(cid="c2", eid=new_id)
        for checked, expected in ((verification(old, new), True), (verification(old, new, complete=False), False),
                                  (verification(old, dict(new, label="insufficient", evidence_ids=[])), False)):
            client = QueueClient([model, checked])
            claims = answer_comparison("SafeConfigParser?", data, client)
            self.assertEqual(bool(claims), expected)
            if expected:
                self.assertEqual([(c["applies_to"], c["evidence_ids"]) for c in claims],
                                 [(["3.11"], [old_id]), (["3.12"], [new_id])])
        with self.assertRaisesRegex(DataError, "bằng chứng không hợp lệ"):
            answer_comparison("SafeConfigParser?", data,
                              QueueClient([model, verification(old, dict(new, evidence_ids=[old_id]))]))

    def test_replacement_claims_require_primary_evidence_and_allow_same_version_references(self):
        data = self.compare("pkgutil.ImpLoader")
        old_id, new_id = [row["chunk_id"] for row in data["sources"].values()]
        reference_id, = [row["chunk_id"] for row in data["references"]]
        old = draft(old_id, "3.11")["claims"][0]
        newer = dict(draft(new_id, "3.12")["claims"][0], evidence_ids=[new_id, reference_id])
        source = verdict(eid=old_id)
        for cited, expected in (([new_id, reference_id], True), ([reference_id], False)):
            checked = dict(verdict("c2", eid=new_id), evidence_ids=cited)
            client = QueueClient([{"status": "answer", "claims": [old, newer]}, verification(source, checked)])
            self.assertEqual(bool(answer_comparison("ImpLoader đổi thế nào?", data, client)), expected)
        for claims in ([old, dict(newer, evidence_ids=[reference_id])],
                       [dict(old, evidence_ids=[old_id, reference_id]), newer]):
            client = QueueClient([{"status": "answer", "claims": claims}])
            self.assertEqual(answer_comparison("ImpLoader đổi thế nào?", data, client), [])
            self.assertEqual(len(client.calls), 1)

    def test_literal_exception_transition_requires_definite_old_behavior(self):
        data = self.compare("random.randrange")
        old, new = data["sources"].values()
        old["text"] += ("\n\nThe exception raised for non-integer values such as randrange(10.5) "
                        "or randrange('10') will be changed from ValueError to TypeError.")
        old_id, new_id = old["chunk_id"], new["chunk_id"]
        question = "randrange(10.5) ném ngoại lệ nào?"
        for text in ("Lời gọi ném ValueError.", "Lời gọi có thể ném ValueError.", "Lời gọi ném ValueError hoặc TypeError.",
                     "Lời gọi sẽ đổi thành TypeError.", "Lời gọi không ném ValueError."):
            with self.subTest(text=text):
                older = dict(draft(old_id, "3.11")["claims"][0], text=text)
                newer = dict(draft(new_id, "3.12")["claims"][0], text="Lời gọi ném TypeError.")
                client = QueueClient([{"status": "answer", "claims": [older, newer]},
                                      verification(verdict(eid=old_id), verdict("c2", eid=new_id))])
                self.assertEqual(bool(answer_comparison(question, data, client)), text == "Lời gọi ném ValueError.")
                transition = client.calls[0]["payload"]["documented_exception_transition"]
                self.assertEqual((transition["current_exception"], transition["future_exception"]),
                                 ("ValueError", "TypeError"))
        client = QueueClient([{"status": "insufficient_evidence", "claims": []}])
        answer_comparison("randrange(10.0) ném ngoại lệ nào?", data, client)
        self.assertNotIn("documented_exception_transition", client.calls[0]["payload"])

    def test_qa_comparison_keeps_offline_sources_visible_on_model_failure(self):
        from streamlit.testing.v1 import AppTest
        app = AppTest.from_file(str(ROOT / "app.py")).run()
        app.sidebar.radio[0].set_value("Hỏi đáp Python 3.12").run()
        app.selectbox[0].set_value("Python 3.11 và 3.12").run()
        app.text_area[0].input("Tìm tệp theo mẫu trong thư mục con khác thế nào?")
        with (patch("src.compatibility.qa_compare_312.compare_api_312", side_effect=self.compare),
              patch("src.ui.qa312_ui.GeminiClient", side_effect=RuntimeError("Provider unavailable")) as provider):
            app.button[0].click().run()
            provider.assert_not_called()
            self.assertEqual([box.value for box in app.subheader], ["pathlib.Path.rglob", "Python 3.11", "Python 3.12"])
            next(radio for radio in app.radio if radio.label == "Cách trả lời").set_value(
                "Trả lời và kiểm chứng bằng Gemini")
            app.text_area[0].input("SafeConfigParser thay đổi thế nào?")
            app.button[0].click().run()
            self.assertIn("Provider unavailable", app.error[0].value)
            self.assertIn("configparser.SafeConfigParser", [box.value for box in app.subheader])
            self.assertNotIn("pathlib.Path.rglob", [box.value for box in app.subheader])
            sources = self.compare("configparser.SafeConfigParser")["sources"]
            old_id, new_id = [source["chunk_id"] for source in sources.values()]
            older = dict(draft(old_id, "3.11")["claims"][0], text="Python 3.11 vẫn có SafeConfigParser.")
            newer = dict(draft(new_id, "3.12")["claims"][0], text="Python 3.12 dùng ConfigParser thay thế.")
            provider.side_effect = None
            provider.return_value = QueueClient([{"status": "answer", "claims": [older, newer]},
                                                 verification(verdict(eid=old_id), verdict("c2", eid=new_id))])
            app.button[0].click().run()
            self.assertFalse(app.error)
            self.assertTrue({older["text"], newer["text"]} <= {item.value for item in app.text})
            for row in sources.values():
                self.assertIn(f"[{row['chunk_id']}]({row['url']})", [item.value for item in app.markdown])
        app.selectbox[0].set_value("Python 3.12").run()
        self.assertFalse(app.subheader)
        self.assertFalse(app.exception)
