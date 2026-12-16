import importlib.util
import unittest

from src.core.common import ROOT
from src.compatibility.compatibility_rules import RGLOB_DOC
from src.compatibility.scanner import scan_rglob


class CompatibilityTests(unittest.TestCase):
    def test_scan_sample_and_edit(self):
        sample = (ROOT / "examples/compatibility/rglob_case.py").read_text(encoding="utf-8")
        findings = scan_rglob(sample, "3.11")
        self.assertEqual(len(findings), 1)
        line, expression = findings[0]
        self.assertIn(expression, sample.splitlines()[line - 1])
        self.assertEqual(expression, 'root.rglob("*.csv", case_sensitive=False)')
        self.assertEqual(scan_rglob(sample.replace(", case_sensitive=False)", ")"), "3.11"), [])
        self.assertEqual(scan_rglob(sample, "3.12"), [])
        self.assertEqual(scan_rglob("\n" + sample, "3.10")[0][0], line + 1)

    def test_alias_and_unrelated_object(self):
        source = """import pathlib as pl
from pathlib import Path as P
root = P(".")
root.rglob("*", case_sensitive=True)
pl.Path(".").rglob("*", case_sensitive=None)
root = MyCollection()
root.rglob("*", case_sensitive=True)
"""
        self.assertEqual([line for line, _ in scan_rglob(source, "3.11")], [4, 5])

    def test_local_shadow_and_branch(self):
        source = """from pathlib import Path
root = Path(".")
def scan(root):
    root.rglob("*", case_sensitive=True)
if custom:
    root = MyCollection()
root.rglob("*", case_sensitive=True)
"""
        self.assertEqual(scan_rglob(source, "3.11"), [])

    def test_syntax_errors_even_on_supported_target(self):
        with self.assertRaises(SyntaxError):
            scan_rglob("if:", "3.12")

    def test_comprehension_targets_do_not_shadow_the_outer_path(self):
        call = 'root.rglob("*", case_sensitive=True)'
        for expression in (f"[{call} for root in {call}]",
                           f"{{{call} for root in {call}}}",
                           f"{{root: {call} for root in {call}}}",
                           f"({call} for root in {call})"):
            with self.subTest(expression=expression):
                source = f"from pathlib import Path\nroot = Path('.')\n{expression}\n{call}"
                self.assertEqual(scan_rglob(source, "3.11"), [(3, call), (4, call)])
                self.assertEqual(scan_rglob(source, "3.12"), [])

    def test_shadowing_in_filters_and_later_generators_stays_local(self):
        call = 'root.rglob("*", case_sensitive=True)'
        source = (f"from pathlib import Path\nroot = Path('.')\n"
                  f"[item for (root, _) in pairs if {call} for item in {call}]\n"
                  f"{call}\n[(root := item) for item in values]\n{call}")
        self.assertEqual(scan_rglob(source, "3.10"), [(4, call)])

    @unittest.skipUnless(importlib.util.find_spec("streamlit"), "Streamlit chưa được cài")
    def test_scanner_ui(self):
        from streamlit.testing.v1 import AppTest

        app = AppTest.from_file(str(ROOT / "app.py")).run()
        app.sidebar.radio[0].set_value("Kiểm tra tương thích").run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.warning), 1)
        self.assertIn("dòng 18", app.warning[0].value)
        self.assertTrue(any(RGLOB_DOC in item.value for item in app.markdown))
        app.selectbox[0].set_value("3.12").run()
        self.assertFalse(app.warning)
        app.selectbox[0].set_value("3.11").run()
        app.text_area[0].input(app.text_area[0].value.replace(", case_sensitive=False)", ")")).run()
        self.assertFalse(app.warning)
        self.assertTrue(app.info)
