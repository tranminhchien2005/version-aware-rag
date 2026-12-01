import unittest
from unittest.mock import Mock

from streamlit.testing.v1 import AppTest

from src.api_compare import compare_api
from tests.fixtures import chunk, retriever


def passage(cid, version, body, start=0):
    row = chunk(cid, version)
    row.update(url=row["url"] + "#demo.method", parent_id="definition", parent_start=start,
               parent_end=start + len(body), source_sha256="fixture", text="Repeated header\n" + body)
    return row


class ApiCompareTests(unittest.TestCase):
    def setUp(self):
        intro = "method(x)\n\n"
        old = intro + "Old value."
        first = intro + "New "
        extra = dict(passage("note", "3.11", "Repeated version note"), parent_start=None, parent_end=None)
        self.index = retriever([passage("old", "3.10", old), passage("end", "3.11", "value.", len(first)),
                                passage("start", "3.11", first), extra])
        self.factory = Mock(return_value=self.index)

    def test_reassembles_paragraphs_and_cites_every_piece_in_order(self):
        output = compare_api(" demo.method() ", self.factory)
        self.assertEqual(output["status"], "changed")
        self.assertEqual(output["changes"], [{"3.10": [{"text": "Old value.", "ids": ["old"]}],
                                              "3.11": [{"text": "New value.", "ids": ["start", "end"]}]}])

    def test_identical_text_with_different_chunk_boundaries(self):
        self.index.chunks[0]["text"] = self.index.chunks[0]["text"].replace("Old", "New")
        self.assertEqual(compare_api("demo.method", self.factory)["status"], "identical")

    def test_gap_prevents_comparison_and_history_cannot_supply_missing_side(self):
        self.index.chunks[1]["parent_start"] += 1
        output = compare_api("demo.method", self.factory)
        self.assertEqual((output["status"], output["changes"]), ("unaligned", []))
        self.index.chunks[0]["evidence_role"] = "history_note"
        output = compare_api("demo.method", self.factory)
        self.assertEqual((output["status"], output["sources"]["3.10"]), ("missing", []))

    def test_invalid_query_does_not_load_index(self):
        with self.assertRaises(ValueError):
            compare_api("what is new?", self.factory)
        self.factory.assert_not_called()

    def test_streamlit_comparison_and_replacement_of_previous_results(self):
        from unittest.mock import patch
        from src.common import ROOT

        with patch("src.api_compare_ui.compare_api",
                   side_effect=lambda name, factory: compare_api(name, self.factory)):
            app = AppTest.from_file(str(ROOT / "app.py")).run()
            app.sidebar.radio[0].set_value("So sánh API").run()
            self.factory.assert_not_called()
            app.text_input[0].input("demo.method")
            app.button[0].click().run()
            self.assertFalse(app.exception)
            self.assertEqual(len(app.columns), 2)
            self.assertIn("New value.", [t.value for t in app.text])
            self.assertTrue(any("[end]" in t.value for t in app.markdown))
            app.text_input[0].input("absent.symbol")
            app.button[0].click().run()
            self.assertEqual(len(app.info), 2)
            self.assertFalse(app.text)
            app.text_input[0].input("?")
            app.button[0].click().run()
            self.assertTrue(app.error)
            self.assertFalse(app.info)
