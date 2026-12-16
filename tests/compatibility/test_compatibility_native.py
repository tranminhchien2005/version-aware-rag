import contextlib
from io import StringIO
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from scripts.audit.check_compatibility import main
from scripts.audit.summarize_compatibility import render_summary
from src.compatibility.compatibility_native import FSTRING_RULE_ID, HOST_VERSION, NativeSyntax


class NativeCompatibilityTests(unittest.TestCase):
    def test_current_interpreter_compiles_without_executing_source(self):
        native = NativeSyntax({HOST_VERSION: sys.executable})
        source = "raise RuntimeError('must not execute')\n"
        self.assertEqual(native.scan(source, (HOST_VERSION,)), {HOST_VERSION: []})
        with self.assertRaises(SyntaxError):
            native.scan("return 3\n", (HOST_VERSION,))

    def test_mislabeled_interpreter_is_rejected_before_reading_source(self):
        other = "3.12" if HOST_VERSION != "3.12" else "3.11"
        with self.assertRaisesRegex(ValueError, f"cần Python {other}"):
            NativeSyntax({other: sys.executable})

    @unittest.skipUnless(sys.version_info[:2] == (3, 11), "Exercises fallback from the standard Python 3.11 host.")
    def test_new_fstring_can_be_scanned_using_an_accepting_interpreter(self):
        with patch("src.compatibility.compatibility_native._worker", side_effect=["3.12.10", None, {"3.11": [], "3.12": []}]) as run:
            native = NativeSyntax({"3.12": "configured-python"})
            results = native.scan('label = f"{obj["key"]}"\n', ("3.11", "3.12"))
        self.assertEqual([call.args[1] for call in run.call_args_list], ["version", "check", "scan"])
        self.assertEqual(results["3.11"][0]["rule_id"], FSTRING_RULE_ID)
        self.assertEqual(results["3.12"], [])

    def test_cli_records_exact_interpreter_version(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "file.py"
            path.write_text("pass", encoding="utf-8")
            output = StringIO()
            with contextlib.redirect_stdout(output):
                self.assertEqual(main([str(path), "--target", HOST_VERSION, "--format", "json",
                                       "--python-exe", f"{HOST_VERSION}={sys.executable}"]), 0)
        report = json.loads(output.getvalue())
        self.assertTrue(report["syntax_parsers"][HOST_VERSION].startswith(HOST_VERSION + "."))
        self.assertEqual(report["finding_count"], 0)

    def test_sarif_and_summary_show_the_compiler_used_for_the_target(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            path = root / "file.py"
            path.write_text("pass\n", encoding="utf-8")
            output = StringIO()
            with contextlib.redirect_stdout(output):
                self.assertEqual(main([str(path), "--root", str(root), "--target", HOST_VERSION, "--format", "sarif",
                                       "--python-exe", f"{HOST_VERSION}={sys.executable}"]), 0)
        sarif = json.loads(output.getvalue())
        version = sarif["runs"][0]["properties"]["pythonCompatibility/syntaxParser"]
        self.assertTrue(version.startswith(HOST_VERSION + "."))
        self.assertIn(f"Bộ biên dịch đã dùng · {version}", render_summary(sarif, "scan"))
