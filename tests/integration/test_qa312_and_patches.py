from io import BytesIO
import importlib.util
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from scripts.evaluate.evaluate_qa312 import CASES
from scripts.evaluate import qa312_regression
from src.core.common import ROOT
from src.compatibility.compatibility_archives import scan_uploads
from src.compatibility.compatibility_patch import preview_configparser
from src.retrieval.qa312 import answer, load_library, lookup
from tests.fixtures import QueueClient, draft, verification, verdict


class PreviewTests(unittest.TestCase):
    def test_zip_and_plain_files_keep_distinct_sources_and_import_bindings(self):
        direct = "from configparser import (\n    SafeConfigParser,\n)\np = SafeConfigParser()\n"
        alias = "import configparser as cp\nlabel = 'á'; p = cp.SafeConfigParser()\n"
        zipped = BytesIO()
        with ZipFile(zipped, "w") as archive:
            archive.writestr("example.py", direct)
        sources = {}
        report = scan_uploads([("example.py", alias.encode()), ("input.zip", zipped.getvalue())],
                              "3.12", sources=sources)
        for file in report["files"]:
            source = sources[file["path"]]
            diff = preview_configparser(source, file["findings"][0], "3.12", file["path"])
            expected = "+    ConfigParser as SafeConfigParser," if source == direct else "+label = 'á'; p = cp.ConfigParser()"
            self.assertIn(expected, diff)
            self.assertEqual(source, direct if file["path"].endswith("!/example.py") else alias)

    def test_preview_changes_only_selected_use(self):
        source = "from configparser import SafeConfigParser as C\nimport configparser as cp\np = cp.SafeConfigParser()"
        report = scan_uploads([("a.py", source.encode())], "3.12")
        first, second = report["files"][0]["findings"]
        self.assertIn("+from configparser import ConfigParser as C", preview_configparser(source, first, "3.12", "a.py"))
        self.assertIn("+p = cp.ConfigParser()", preview_configparser(source, second, "3.12", "a.py"))


class LibraryTests(unittest.TestCase):
    @unittest.skipUnless(importlib.util.find_spec("streamlit"), "Streamlit chưa được cài")
    def test_gemini_error_keeps_current_offline_sources_visible(self):
        from streamlit.testing.v1 import AppTest
        app = AppTest.from_file(str(ROOT / "app.py")).run()
        app.sidebar.radio[0].set_value("Hỏi đáp Python 3.12").run()
        app.text_area[0].input("tomllib.loads parse_float")
        next(radio for radio in app.radio if radio.label == "Cách trả lời").set_value(
            "Trả lời và kiểm chứng bằng Gemini")
        with patch("src.ui.qa312_ui.GeminiClient", side_effect=RuntimeError("Provider unavailable")):
            app.button[0].click().run()
        self.assertFalse(app.exception)
        self.assertIn("Provider unavailable", app.error[0].value)
        self.assertTrue(any("tomllib.load " in expander.label for expander in app.expander))

    @unittest.skipUnless(importlib.util.find_spec("streamlit"), "Streamlit chưa được cài")
    def test_app_source_lookup_and_inline_patch(self):
        from streamlit.testing.v1 import AppTest
        app = AppTest.from_file(str(ROOT / "app.py")).run()
        app.sidebar.radio[0].set_value("Hỏi đáp Python 3.12").run()
        app.text_area[0].input("Làm sao chia iterable thành từng nhóm?")
        app.button[0].click().run()
        self.assertFalse(app.exception)
        self.assertIn("itertools.batched", app.expander[0].label)
        app.sidebar.radio[0].set_value("Kiểm tra tương thích").run()
        app.selectbox[0].set_value("3.12").run()
        app.text_area[0].input("from configparser import SafeConfigParser\np = SafeConfigParser()").run()
        next(c for c in app.checkbox if c.label == "Xem trước bản vá").check().run()
        self.assertFalse(app.exception)
        self.assertTrue(any("+from configparser import ConfigParser as SafeConfigParser" in c.value for c in app.code))

    def test_bundled_sources_cover_reference_answers(self):
        pages = load_library()
        for question, symbol, fact in CASES:
            with self.subTest(question=question):
                rows = lookup(question, pages)
                if symbol:
                    self.assertEqual(rows[0]["section"], symbol)
                    self.assertTrue(all(row["url"].startswith("https://docs.python.org/3.12/") for row in rows))
                    self.assertIn(fact.casefold(), " ".join(" ".join(row["text"].split()) for row in rows).casefold())
                else:
                    self.assertFalse(rows)

    def test_verified_answer_requires_coverage(self):
        question = "math.isqrt?"
        rows = lookup(question, load_library())
        cid = rows[0]["chunk_id"]
        for complete in (True, False):
            client = QueueClient([draft(cid, "3.12"), verification(verdict(eid=cid), complete=complete)])
            self.assertEqual(bool(answer(question, rows, client)), complete)

    def test_linked_exception_requires_both_verified_citations(self):
        question = "json.loads ném ngoại lệ nào nếu JSON sai cú pháp?"
        rows = lookup(question, load_library())
        ids = [item["chunk_id"] for item in rows]
        self.assertEqual([item["section"] for item in rows], ["json.loads", "json.load"])
        for citations in (ids, ids[:1], ids[1:]):
            model = draft(ids[0], "3.12")
            model["claims"][0].update(text="JSON sai cú pháp gây JSONDecodeError.", evidence_ids=ids)
            checked = verdict(eid=ids[0])
            checked["evidence_ids"] = citations
            client = QueueClient([model, verification(checked)])
            self.assertEqual(bool(answer(question, rows, client)), citations == ids)
            for call in client.calls:
                link, = call["payload"]["documented_relationships"]
                self.assertIn("instead of a file-like object", link["scope_quote"])
                self.assertEqual(link["evidence_ids"], ids)
                self.assertTrue(any(line.startswith("JSONDecodeError") for line in link["documented_exceptions"]))

    def test_parameter_reference_keeps_parameter_scope_and_citations(self):
        pages = load_library()
        cases = (("tomllib.loads", "parse_float", "ValueError"), ("json.dumps", "allow_nan", "ValueError"))
        for symbol, parameter, outcome in cases:
            with self.subTest(symbol=symbol):
                question = f"{symbol} với {parameter} hoạt động thế nào?"
                rows = lookup(question, pages)
                ids = [item["chunk_id"] for item in rows]
                self.assertEqual([item["section"] for item in rows], [symbol, symbol.removesuffix("s")])
                for citations in (ids, ids[1:]):
                    model = draft(ids[0], "3.12")
                    model["claims"][0].update(text=f"{parameter} có thể gây {outcome}.", evidence_ids=ids)
                    checked = verdict(eid=ids[0])
                    checked["evidence_ids"] = citations
                    client = QueueClient([model, verification(checked)])
                    self.assertEqual(bool(answer(question, rows, client)), citations == ids)
                    link, = client.calls[0]["payload"]["documented_relationships"]
                    self.assertEqual(link["scope"], "parameters")
                    self.assertEqual(set(link["parameter_definitions"]), {parameter})
                    self.assertIn(outcome, link["parameter_definitions"][parameter])
                    self.assertNotIn("documented_exceptions", link)

    def test_qualified_candidates_follow_question_order_and_module_context(self):
        pages = load_library()
        rows = lookup("Path.walk khác itertools.batched ở đâu?", pages)
        self.assertEqual([item["section"] for item in rows], ["pathlib.Path.walk", "itertools.batched"])
        rows = lookup("Hàm loads của TOML dùng thế nào?", pages)
        self.assertEqual([item["section"] for item in rows], ["tomllib.loads", "tomllib.load"])
        rows = lookup("math.floor(3.11) trả về gì?", pages)
        self.assertEqual(rows[0]["section"], "math.floor")

    def test_descriptive_retrieval_and_linked_parameters(self):
        pages = load_library()
        for case in qa312_regression.CASES:
            with self.subTest(case=case.name):
                rows = lookup(case.question, pages)
                self.assertTrue(qa312_regression.score(case, rows)["source_ok"])
        rows = lookup("Gom nhóm các phần tử liền nhau trong dãy có cùng khóa thế nào?", pages)
        self.assertEqual(rows[0]["section"], "itertools.groupby")
        rows = lookup("json.dump ghi JSON và giữ nguyên chữ có dấu thế nào?", pages)
        self.assertEqual(rows[0]["section"], "json.dump")
        question = "Làm sao giữ nguyên chữ có dấu khi xuất JSON?"
        rows = lookup(question, pages)
        client = QueueClient([{"status": "insufficient_evidence", "claims": []}])
        answer(question, rows, client)
        link, = client.calls[0]["payload"]["documented_relationships"]
        self.assertIn("escaped", link["parameter_definitions"]["ensure_ascii"])

    def test_regression_scores_coverage_citation_and_input_controls_separately(self):
        cases = {case.name: case for case in qa312_regression.CASES}
        pages = load_library()
        case = cases["toml-callback-list"]
        rows = lookup(case.question, pages)
        ids = [row["chunk_id"] for row in rows]
        claims = [{"text": "Callback nhận chuỗi.", "evidence_ids": ids},
                  {"text": "Trả list gây ValueError.", "evidence_ids": ids[:1]}]
        score = qa312_regression.score(case, rows, claims)
        self.assertTrue(score["coverage_ok"])
        self.assertFalse(score["citations_ok"])
        incomplete = qa312_regression.score(case, rows, claims[:1])
        self.assertFalse(incomplete["coverage_ok"])
        case = cases["toml-input-control"]
        rows = lookup(case.question, pages)
        claims = [{"text": "Hàm nhận chuỗi, không nhận tệp.", "evidence_ids": ids[:1]},
                  {"text": "tomllib.loads yêu cầu một tệp nhị phân.", "evidence_ids": ids}]
        score = qa312_regression.score(case, rows, claims)
        self.assertTrue(score["coverage_ok"])
        self.assertFalse(score["scope_ok"])

    def test_verifier_gets_both_sources_when_draft_links_only_parameter_definition(self):
        question = "Khi đọc chuỗi TOML, callback xử lý số thực trả list được không?"
        rows = lookup(question, load_library())
        ids = [row["chunk_id"] for row in rows]
        model = draft(ids[1], "3.12")
        model["claims"][0]["text"] = "Nếu callback trả list, tomllib.loads báo ValueError."
        for label in ("supported", "contradicted"):
            checked = verdict(label=label, eid=ids[0])
            checked["evidence_ids"] = ids
            client = QueueClient([model, verification(checked)])
            claims = answer(question, rows, client)
            payload = client.calls[-1]["payload"]
            self.assertEqual(payload["claims"][0]["evidence_ids"], ids)
            self.assertEqual(payload["required_citations_for_linked_claims"], {"c1": ids})
            self.assertEqual(bool(claims), label == "supported")
