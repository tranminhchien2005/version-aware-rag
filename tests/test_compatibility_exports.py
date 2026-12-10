import contextlib
from io import StringIO
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from scripts.check_compatibility import main


class CompatibilityExportTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.source = self.root / "script name.py"
        self.snapshot = self.root / "commit.json"

    def invoke(self, *options, target="3.10", format="json", source=None):
        stdout = StringIO()
        with contextlib.redirect_stdout(stdout):
            code = main([str(source or self.source), "--target", target, "--root", str(self.root),
                         "--format", format, *map(str, options)])
        return code, json.loads(stdout.getvalue())

    def test_same_warning_after_line_shift_and_duplicate_added_warning(self):
        self.source.write_text("import tomllib\n", encoding="utf-8")
        metadata = {"commit": "a" * 40, "working_tree_dirty": False}
        with patch("src.compatibility_exports._git_metadata", return_value=metadata):
            self.assertEqual(self.invoke("--save-snapshot", self.snapshot)[0], 1)
        snapshot = json.loads(self.snapshot.read_text(encoding="utf-8"))
        self.assertEqual(snapshot["git"], metadata)
        self.assertEqual(snapshot["scope"], ["script name.py"])
        self.source.write_text("# moved\n\nimport tomllib\n", encoding="utf-8")
        code, result = self.invoke("--against-snapshot", self.snapshot)
        self.assertEqual(code, 0)
        changes = result["snapshot_comparison"]
        self.assertEqual(changes["persistent"][0]["line"], 3)
        self.assertFalse(changes["introduced"])
        self.source.write_text("# moved\nimport tomllib\nimport tomllib\n", encoding="utf-8")
        code, result = self.invoke("--against-snapshot", self.snapshot)
        self.assertEqual(code, 1)
        self.assertEqual(len(result["snapshot_comparison"]["introduced"]), 1)
        self.assertEqual(len(result["snapshot_comparison"]["persistent"]), 1)
        self.source.write_text("pass\n", encoding="utf-8")
        code, result = self.invoke("--against-snapshot", self.snapshot)
        self.assertEqual(code, 0)
        self.assertEqual(len(result["snapshot_comparison"]["resolved"]), 1)

    def test_mismatched_scope_or_scan_error_cannot_replace_a_snapshot(self):
        self.source.write_text("import tomllib", encoding="utf-8")
        self.invoke("--save-snapshot", self.snapshot)
        original = self.snapshot.read_bytes()
        code, report = self.invoke("--against-snapshot", self.snapshot, target="3.12")
        self.assertEqual(code, 2)
        self.assertIn("Snapshot", report["errors"][0]["message"])
        self.assertEqual(self.invoke("--save-snapshot", self.snapshot)[0], 2)
        self.assertEqual(self.snapshot.read_bytes(), original)
        self.source.write_text("if:", encoding="utf-8")
        missing_snapshot = self.root / "broken.json"
        self.assertEqual(self.invoke("--save-snapshot", missing_snapshot)[0], 2)
        self.assertFalse(missing_snapshot.exists())

    def test_sarif_uses_relative_uris_and_reports_snapshot_baseline_states(self):
        self.source.write_text("import tomllib\n", encoding="utf-8")
        self.invoke("--save-snapshot", self.snapshot)
        self.source.write_text("\nimport tomllib\nimport math\nmath.exp2(3)\n", encoding="utf-8")
        code, sarif = self.invoke("--against-snapshot", self.snapshot, format="sarif")
        self.assertEqual(code, 1)
        self.assertEqual(sarif["version"], "2.1.0")
        run, = sarif["runs"]
        self.assertEqual(run["automationDetails"]["id"], "python-compatibility/3.10/")
        self.assertEqual([row["baselineState"] for row in run["results"]], ["unchanged", "new"])
        location = run["results"][0]["locations"][0]["physicalLocation"]
        self.assertEqual(location["artifactLocation"]["uri"], "script%20name.py")
        self.assertEqual(location["region"]["startLine"], 2)
        self.assertIn("pythonCompatibility/v1", run["results"][0]["partialFingerprints"])

    def test_sarif_keeps_run_separate_for_each_target_and_includes_scan_errors(self):
        self.source.write_text("import tomllib\n", encoding="utf-8")
        (self.root / "broken.py").write_text("if:", encoding="utf-8")
        code, sarif = self.invoke(target="all", format="sarif", source=self.root)
        self.assertEqual(code, 2)
        self.assertEqual([len(run["results"]) for run in sarif["runs"]], [1, 0, 0])
        for run in sarif["runs"]:
            invocation = run["invocations"][0]
            self.assertFalse(invocation["executionSuccessful"])
            self.assertIn("broken.py", invocation["toolExecutionNotifications"][0]["message"]["text"])

    def test_patch_keeps_raw_source_and_relative_paths_in_a_directory(self):
        folder = self.root / "pkg"
        folder.mkdir()
        source = folder / "script name.py"
        original = b"# coding: latin-1\r\nfrom imp import reload, cache_from_source  # caf\xe9\r\n"
        source.write_bytes(original)
        self.source.write_text("from configparser import SafeConfigParser\n", encoding="utf-8")
        diff = self.root / "compatibility.diff"
        code, report = self.invoke("--patch-out", diff, source=self.root, target="all")
        self.assertEqual(code, 1)
        self.assertEqual(report["patch"], {"status": "written", "path": str(diff), "target_version": "3.12",
                                           "files_changed": 2, "findings_resolved": 2})
        self.assertEqual(source.read_bytes(), original)
        self.assertIn(b"--- a/pkg/script name.py\t", diff.read_bytes())
        self.assertIn(b"+from importlib.util import cache_from_source  # caf\xe9\r\n", diff.read_bytes())
        self.assertIn(b"+from configparser import ConfigParser as SafeConfigParser", diff.read_bytes())
        self.assertEqual([run["finding_count"] for run in report["targets"]], [0, 0, 2])

    def test_snapshot_patch_fixes_introduced_findings_only_and_keeps_sarif_states(self):
        self.source.write_text("from imp import reload\n", encoding="utf-8")
        self.assertEqual(self.invoke("--save-snapshot", self.snapshot, target="all")[0], 1)
        self.source.write_text("\nfrom imp import reload\nfrom imp import cache_from_source\n", encoding="utf-8")
        diff = self.root / "compatibility.diff"
        code, sarif = self.invoke("--against-snapshot", self.snapshot, "--patch-out", diff, target="all", format="sarif")
        self.assertEqual(code, 1)
        latest = sarif["runs"][-1]["results"]
        self.assertEqual([row["baselineState"] for row in latest], ["unchanged", "new"])
        self.assertIn(b" from imp import reload", diff.read_bytes())
        self.assertNotIn(b"+from importlib import reload", diff.read_bytes())
        self.assertIn(b"+from importlib.util import cache_from_source", diff.read_bytes())

    def test_zip_patch_uses_unpack_root_and_keeps_scan_errors(self):
        archive = self.root / "release.zip"
        with ZipFile(archive, "w") as zipped:
            zipped.writestr("pkg/one.py", "from imp import reload\n")
            zipped.writestr("pkg/two.py", "from configparser import SafeConfigParser\n")
            zipped.writestr("broken.py", "if:")
        original = archive.read_bytes()
        diff = self.root / "archive.diff"
        code, report = self.invoke("--patch-out", diff, target="3.12", source=archive)
        self.assertEqual(code, 2)
        self.assertEqual(report["patch"]["files_changed"], 2)
        self.assertEqual(report["patch"]["findings_resolved"], 2)
        self.assertTrue(report["errors"][0]["path"].endswith("release.zip!/broken.py"))
        self.assertEqual(archive.read_bytes(), original)
        self.assertIn(b"--- a/pkg/one.py\t", diff.read_bytes())
        self.assertIn(b"+++ b/pkg/two.py\t", diff.read_bytes())
        self.assertNotIn(b"release.zip", diff.read_bytes())

    def test_empty_preview_preserves_exit_codes_and_existing_destination(self):
        diff = self.root / "compatibility.diff"
        for text, expected in (("pass\n", 0), ("from imp import find_module\n", 1), ("if:\n", 2)):
            self.source.write_text(text, encoding="utf-8")
            code, report = self.invoke("--patch-out", diff, target="3.12")
            self.assertEqual(code, expected)
            self.assertEqual(report["patch"]["status"], "empty")
            self.assertFalse(diff.exists())
        diff.write_bytes(b"existing patch")
        code, report = self.invoke("--patch-out", diff, target="3.12")
        self.assertEqual(code, 2)
        self.assertEqual(report["patch"]["status"], "skipped")
        self.assertEqual(diff.read_bytes(), b"existing patch")

    def test_patch_skips_a_source_changed_after_its_scan(self):
        diff = self.root / "compatibility.diff"
        self.source.write_text("from imp import reload\n", encoding="utf-8")
        with patch("scripts.check_compatibility._process_snapshots",
                   side_effect=lambda *_: self.source.write_text("from imp import reload  # edited\n", encoding="utf-8")):
            code, report = self.invoke("--patch-out", diff, target="3.12")
        self.assertEqual(code, 2)
        self.assertIn("đã thay đổi sau lượt quét", report["errors"][0]["message"])
        self.assertFalse(diff.exists())
