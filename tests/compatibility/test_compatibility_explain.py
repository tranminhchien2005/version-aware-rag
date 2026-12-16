from collections import defaultdict
from html import escape
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from urllib.parse import urldefrag

from scripts.build.build_compatibility_sources import build_snapshot
from src.compatibility.api_compare_312 import BASELINE_MARKERS, compare_api_312
from src.core.common import ROOT, DataError, digest, read_json, write_json
from src.compatibility.compatibility_explain import (RULE_SOURCES, SOURCE_MARKERS, compatibility_context,
                                       generate_compatibility_explanation, load_compatibility_sources)
from tests.fixtures import QueueClient, verification, verdict


def make_pages(source_markers=SOURCE_MARKERS):
    sections = defaultdict(list)
    for url, markers in source_markers.items():
        page, fragment = urldefrag(url)
        text = escape(". ".join(markers))
        sections[page].append(f'<section id="{fragment}"><h2>{fragment}</h2><p>{text}</p></section>')
    return {page: (("<main>" + "".join(units) + "</main>").encode(), "Synthetic Python 3.12 page")
            for page, units in sections.items()}


class CompatibilityExplanationTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "index.json"
        self.pages = make_pages()
        self.snapshot = build_snapshot(self.path, get_page=self.pages.__getitem__)

    def context(self, rule_id="PY-PATH-GLOB-CASE", target="3.11"):
        return compatibility_context(rule_id, target, path=self.path)

    def test_each_rule_retrieves_only_its_approved_312_sections(self):
        self.assertEqual(len(self.snapshot["pages"]), 4)
        for rule_id, urls in RULE_SOURCES.items():
            target = "3.11" if rule_id.startswith(("PY-PATH-", "PY-SYNTAX-")) else "3.12"
            with self.subTest(rule=rule_id):
                result = self.context(rule_id, target)
                self.assertEqual([item["url"] for item in result["evidence"]], list(urls))
                self.assertEqual({item["source_version"] for item in result["evidence"]}, {"3.12"})
                self.assertEqual(result["target"], target)
        with self.assertRaises(DataError):
            self.context(target="3.12")
        with self.assertRaises(DataError):
            self.context("PY-IMP-REMOVED", "3.11")

    def test_missing_or_changed_anchors_keep_the_previous_snapshot(self):
        content = self.path.read_bytes()
        page = next(iter(self.pages))
        self.pages[page] = (b"<main><section id='unrelated'><p>new wording</p></section></main>", "Synthetic")
        with self.assertRaises(DataError):
            build_snapshot(self.path, get_page=self.pages.__getitem__)
        self.assertEqual(self.path.read_bytes(), content)
        snapshot = read_json(self.path)
        snapshot["passages"][next(iter(SOURCE_MARKERS))]["source_version"] = "3.11"
        snapshot["snapshot_id"] = digest({key: value for key, value in snapshot.items() if key != "snapshot_id"})
        write_json(self.path, snapshot)
        with self.assertRaises(DataError):
            load_compatibility_sources(self.path)

    def test_model_explanation_requires_verified_citations_and_sends_rule_context_only(self):
        context = dict(self.context(), expression="private code", filename="private filename")
        citation = context["evidence"][0]["chunk_id"]
        draft = {"status": "answer", "claims": [{"text": "Tài liệu ghi mốc thêm case_sensitive.",
                 "applies_to": ["3.12"], "evidence_ids": [citation]}]}
        accepted = QueueClient([draft, verification(verdict(eid=citation))])
        claims = generate_compatibility_explanation(context, accepted)
        self.assertEqual(claims[0]["evidence_ids"], [citation])
        self.assertEqual([call["purpose"] for call in accepted.calls], ["generate", "verify"])
        for call in accepted.calls:
            self.assertEqual(set(call["payload"]["finding"]), {"symbol", "target", "message", "suggestion"})
        declined = QueueClient([draft, verification(verdict(label="contradicted", eid=citation))])
        self.assertEqual(generate_compatibility_explanation(context, declined), [])
        incomplete = QueueClient([draft, verification(verdict(eid=citation), complete=False)])
        self.assertEqual(generate_compatibility_explanation(context, incomplete), [])
        wrong_version = {"status": "answer", "claims": [dict(draft["claims"][0], applies_to=["3.11"])]}
        with self.assertRaises(DataError):
            generate_compatibility_explanation(context, QueueClient([wrong_version]))
        wrong_id = {"status": "answer", "claims": [dict(draft["claims"][0], evidence_ids=["unrelated"])]}
        with self.assertRaises(DataError):
            generate_compatibility_explanation(context, QueueClient([wrong_id]))

    def test_editor_retrieves_312_passage_and_offers_verified_explanation(self):
        from streamlit.testing.v1 import AppTest

        result = self.context("PY-PATH-RGLOB-CASE", "3.11")
        claim = {"text": "Giải thích đã được kiểm chứng.", "evidence_ids": [result["evidence"][0]["chunk_id"]]}
        app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=15).run()
        app.sidebar.radio[0].set_value("Kiểm tra tương thích").run()
        with (patch("src.ui.compatibility_ui.compatibility_context", return_value=result) as get_context,
              patch("src.ui.compatibility_ui.lookup_sources") as legacy,
              patch("src.ui.compatibility_ui.GeminiClient") as client,
              patch("src.ui.compatibility_ui.generate_compatibility_explanation", return_value=[claim])):
            button = next(item for item in app.button if item.label == "Giải thích với tài liệu Python 3.12")
            get_context.assert_not_called()
            button.click().run()
            get_context.assert_called_with("PY-PATH-RGLOB-CASE", "3.11")
            legacy.assert_not_called()
            client.assert_not_called()
            self.assertIn(result["evidence"][0]["text"], [item.value for item in app.text])
            next(item for item in app.button if item.label == "Hỏi Gemini về cảnh báo").click().run()
            client.assert_called_once()
            self.assertIn(claim["text"], [item.value for item in app.text])
            app.text_area[0].input("pass").run()
            self.assertNotIn(claim["text"], [item.value for item in app.text])
            self.assertFalse(app.exception)

    def test_editor_can_compare_versions_without_leaving_the_current_code(self):
        from streamlit.testing.v1 import AppTest

        old = self.path.with_name("baseline.json")
        build_snapshot(old, version="3.11", get_page=make_pages(BASELINE_MARKERS).__getitem__)
        context = self.context("PY-PATH-RGLOB-CASE", "3.11")
        real_result = compare_api_312("pathlib.Path.rglob", old_path=old, new_path=self.path)
        app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=15).run()
        app.sidebar.radio[0].set_value("Kiểm tra tương thích").run()
        edited = "from pathlib import Path\nPath('.').rglob('*', case_sensitive=True)\n"
        app.text_area[0].input(edited).run()
        with (patch("src.ui.compatibility_ui.compatibility_context", return_value=context),
              patch("src.ui.compatibility_ui.compare_api_312", return_value=real_result) as compare,
              patch("src.ui.compatibility_ui.GeminiClient") as gemini):
            next(item for item in app.button if item.label == "Giải thích với tài liệu Python 3.12").click().run()
            compare.assert_not_called()
            next(item for item in app.checkbox if item.label == "Đối chiếu với Python 3.11").check().run()
            compare.assert_called_with("pathlib.Path.rglob")
            self.assertEqual(app.text_area[0].value, edited)
            self.assertIn(real_result["sources"]["3.11"]["text"], [item.value for item in app.text])
            self.assertIn(real_result["sources"]["3.12"]["text"], [item.value for item in app.text])
            self.assertFalse(app.exception)
            gemini.assert_not_called()
