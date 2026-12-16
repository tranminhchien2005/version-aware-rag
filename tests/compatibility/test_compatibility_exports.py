import contextlib
import csv
from io import StringIO
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from scripts.audit.check_compatibility import main
from scripts.audit.summarize_compatibility import main as summarize_cli, render_summary


class CompatibilityExportTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.source = self.root / "script name.py"
        self.snapshot = self.root / "commit.json"

    def invoke(self, *options, target="3.10", format="json", source=None, manifest=None):
        stdout = StringIO()
        paths = ["--paths-from", str(manifest)] if manifest is not None else [str(source or self.source)]
        with contextlib.redirect_stdout(stdout):
            code = main([*paths, "--target", target, "--root", str(self.root),
                         "--format", format, *map(str, options)])
        return code, json.loads(stdout.getvalue())

    def test_same_warning_after_line_shift_and_duplicate_added_warning(self):
        self.source.write_text("import tomllib\n", encoding="utf-8")
        metadata = {"commit": "a" * 40, "working_tree_dirty": False}
        with patch("src.compatibility.compatibility_exports._git_metadata", return_value=metadata):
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

    def test_manifest_keeps_the_same_snapshot_scope_for_added_and_deleted_files(self):
        manifest = self.root / "paths"
        manifest.write_bytes(b"script name.py\0deleted.py\0new file.PY\0")
        deleted = self.root / "deleted.py"
        deleted.write_text("from imp import reload\n", encoding="utf-8")
        self.source.write_text("from imp import reload\n", encoding="utf-8")
        (self.root / "outside.py").write_text("if:", encoding="utf-8")
        code, report = self.invoke("--save-snapshot", self.snapshot, target="3.12", manifest=manifest)
        self.assertEqual((code, report["files_scanned"], report["errors"]), (1, 2, []))
        self.assertEqual(json.loads(self.snapshot.read_text(encoding="utf-8"))["scope"],
                         ["deleted.py", "new file.PY", "script name.py"])

        deleted.unlink()
        (self.root / "new file.PY").write_text("from imp import cache_from_source\n", encoding="utf-8")
        self.source.write_text("\nfrom imp import reload\n", encoding="utf-8")
        code, report = self.invoke("--against-snapshot", self.snapshot, target="3.12", manifest=manifest)
        self.assertEqual((code, report["files_scanned"], report["errors"]), (1, 2, []))
        changes = report["snapshot_comparison"]
        self.assertEqual([row["path"] for row in changes["introduced"]], ["new file.PY"])
        self.assertEqual([row["path"] for row in changes["resolved"]], ["deleted.py"])
        self.assertEqual([row["path"] for row in changes["persistent"]], ["script name.py"])

    def test_empty_manifest_scans_zero_files_and_unsafe_paths_are_rejected(self):
        self.source.write_text("if:", encoding="utf-8")
        manifest = self.root / "paths"
        manifest.touch()
        code, sarif = self.invoke("--patch-out", self.root / "unused.diff", target="all", format="sarif", manifest=manifest)
        self.assertEqual(code, 0)
        self.assertIn("Đã quét **0** tệp", render_summary(sarif, "scan", scan_scope="Tệp Python thay đổi trong PR"))
        self.assertFalse((self.root / "unused.diff").exists())
        for content in (b"../escape.py\0", b"script name.py", b"/outside.py\0"):
            with self.subTest(content=content):
                manifest.write_bytes(content)
                stderr = StringIO()
                with contextlib.redirect_stderr(stderr), self.assertRaises(SystemExit) as rejected:
                    self.invoke(target="all", manifest=manifest)
                self.assertEqual(rejected.exception.code, 2)
                self.assertIn("đường dẫn", stderr.getvalue())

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

    def test_patch_filters_intersect_file_and_rule_without_hiding_scan_findings(self):
        self.source.write_text("from imp import reload\nfrom configparser import SafeConfigParser\n", encoding="utf-8")
        (self.root / "other.py").write_text("from imp import reload\n", encoding="utf-8")
        (self.root / "ignored.py").write_text("from imp import reload\n", encoding="utf-8")
        diff = self.root / "filtered.diff"
        code, sarif = self.invoke("--patch-out", diff, "--patch-file", "./script name.py", "--patch-file", "other.py",
                                  "--patch-rule", "PY-IMP-REMOVED", source=self.root, target="3.12", format="sarif")
        self.assertEqual(code, 1)
        self.assertIn(b"--- a/script name.py", diff.read_bytes())
        self.assertIn(b"--- a/other.py", diff.read_bytes())
        self.assertNotIn(b"--- a/ignored.py", diff.read_bytes())
        self.assertNotIn(b"+from configparser import ConfigParser", diff.read_bytes())
        reasons = [row["properties"]["pythonCompatibility/patch"]["reasonCode"] for row in sarif["runs"][0]["results"]]
        self.assertCountEqual(reasons, ["verified", "verified", "filteredOut", "filteredOut"])

    def test_patch_file_filter_uses_member_path_in_zip(self):
        archive = self.root / "release.zip"
        with ZipFile(archive, "w") as zipped:
            zipped.writestr("pkg/keep.py", "from imp import reload\n")
            zipped.writestr("pkg/skip.py", "from imp import reload\n")
        diff = self.root / "filtered.diff"
        code, report = self.invoke("--patch-out", diff, "--patch-file", "pkg/keep.py", source=archive, target="3.12")
        self.assertEqual((code, report["finding_count"], report["patch"]["files_changed"]), (1, 2, 1))
        self.assertEqual(report["patch"]["filters"]["excluded_findings"], 1)
        self.assertIn(b"--- a/pkg/keep.py", diff.read_bytes())
        self.assertNotIn(b"--- a/pkg/skip.py", diff.read_bytes())

    def test_patch_plan_reuses_selection_and_verification_without_writing_diff(self):
        self.source.write_text("from imp import cache_from_source\n", encoding="utf-8")
        self.invoke("--save-snapshot", self.snapshot, target="3.12")
        content = ("from imp import cache_from_source\nfrom imp import reload\nfrom imp import find_module\n"
                   "from configparser import SafeConfigParser\nimport asyncore\n")
        self.source.write_text(content, encoding="utf-8")
        with patch("scripts.audit.check_compatibility._write_patch") as write:
            code, report = self.invoke("--patch-plan", "--against-snapshot", self.snapshot,
                                       "--patch-rule", "PY-IMP-REMOVED", target="3.12")
        write.assert_not_called()
        self.assertEqual(code, 1)
        plan = report["patch"]
        self.assertEqual((plan["mode"], plan["status"], plan["files_changed"]), ("plan", "ready", 1))
        self.assertEqual([item["reasonCode"] for item in plan["findings"]],
                         ["existingFinding", "ready", "manualImpMigration", "filteredOut", "noAutomaticRule"])
        self.assertEqual(plan["filters"]["excluded_findings"], 1)
        self.assertTrue(all("artifact" not in item for item in plan["findings"]))
        self.assertEqual(self.source.read_text(encoding="utf-8"), content)

    def test_patch_plan_handles_zip_and_marks_sarif_results_ready_without_artifact(self):
        archive = self.root / "release.zip"
        with ZipFile(archive, "w") as zipped:
            zipped.writestr("pkg/chosen.py", "from imp import reload\n")
            zipped.writestr("pkg/other.py", "from imp import reload\n")
        _, report = self.invoke("--patch-plan", "--patch-file", "pkg/chosen.py", source=archive, target="3.12")
        self.assertEqual([(item["path"], item["status"]) for item in report["patch"]["findings"]],
                         [("pkg/chosen.py", "ready"), ("pkg/other.py", "skipped")])
        _, sarif = self.invoke("--patch-plan", "--patch-file", "pkg/chosen.py", source=archive, target="3.12", format="sarif")
        first = sarif["runs"][0]["results"][0]["properties"]["pythonCompatibility/patch"]
        self.assertEqual((first["status"], first["reasonCode"]), ("ready", "ready"))
        self.assertNotIn("artifact", first)

    def test_manual_exports_include_only_manual_findings_and_python_guidance(self):
        source = self.root / "=sample.py"
        source.write_text("from imp import reload\nfrom imp import find_module\nimport asyncore\nimport tomllib\n", encoding="utf-8")
        markdown = self.root / "manual.md"
        csv_path = self.root / "manual.csv"
        code, report = self.invoke("--patch-plan", "--manual-out", markdown, target="3.12", source=source)
        self.assertEqual((code, report["manual_report"]["findings"]), (1, 2))
        text = markdown.read_text(encoding="utf-8")
        self.assertIn("chuyển đổi thủ công", text)
        self.assertIn("[Tài liệu Python](https://docs.python.org/", text)
        self.assertIn("Chuyển phần xử lý kết nối sang asyncio.", text)
        self.assertNotIn("| 1 | 1 |", text)
        self.assertEqual(self.invoke("--patch-plan", "--manual-out", markdown, target="3.12", source=source)[0], 2)
        self.assertEqual(markdown.read_text(encoding="utf-8"), text)
        self.assertEqual(self.invoke("--patch-plan", "--manual-out", csv_path, target="3.12", source=source)[0], 1)
        with csv_path.open(encoding="utf-8-sig", newline="") as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual([row["Dòng"] for row in rows], ["2", "3"])
        self.assertEqual(rows[0]["Tệp"], "'=sample.py")
        self.assertTrue(all(row["Tài liệu"].startswith("https://docs.python.org/") for row in rows))
        all_versions = self.root / "manual-all.csv"
        _, report = self.invoke("--patch-plan", "--manual-out", all_versions, target="all", source=source)
        self.assertEqual(report["manual_report"]["findings"], 3)
        with all_versions.open(encoding="utf-8-sig", newline="") as stream:
            self.assertEqual([row["Python"] for row in csv.DictReader(stream)], ["3.10", "3.12", "3.12"])

    def test_snapshot_patch_fixes_introduced_findings_only_and_keeps_sarif_states(self):
        self.source.write_text("from imp import reload\n", encoding="utf-8")
        self.assertEqual(self.invoke("--save-snapshot", self.snapshot, target="all")[0], 1)
        self.source.write_text("\nfrom imp import reload\nfrom imp import cache_from_source\n", encoding="utf-8")
        diff = self.root / "compatibility.diff"
        code, sarif = self.invoke("--against-snapshot", self.snapshot, "--patch-out", diff, target="all", format="sarif")
        self.assertEqual(code, 1)
        latest = sarif["runs"][-1]["results"]
        self.assertEqual([row["baselineState"] for row in latest], ["unchanged", "new"])
        patches = [row["properties"]["pythonCompatibility/patch"] for row in latest]
        self.assertEqual([row["reasonCode"] for row in patches], ["existingFinding", "verified"])
        self.assertEqual(patches[1]["artifact"], "compatibility.diff")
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
        with patch("scripts.audit.check_compatibility._process_snapshots",
                   side_effect=lambda *_: self.source.write_text("from imp import reload  # edited\n", encoding="utf-8")):
            code, report = self.invoke("--patch-out", diff, target="3.12")
        self.assertEqual(code, 2)
        self.assertIn("đã thay đổi sau lượt quét", report["errors"][0]["message"])
        self.assertFalse(diff.exists())

    def test_sarif_patch_status_is_per_finding_in_a_partially_patched_file(self):
        self.source.write_text("from imp import reload\nfrom imp import find_module\nimport asyncore\n"
                               "import imp as old\nold.reload(mod)\nold.source_from_cache(path)\n"
                               "import imp as dynamic\nconsume(dynamic)\n", encoding="utf-8")
        diff = self.root / "candidate.diff"
        code, sarif = self.invoke("--patch-out", diff, target="3.12", format="sarif")
        self.assertEqual(code, 1)
        patches = [row["properties"]["pythonCompatibility/patch"] for row in sarif["runs"][0]["results"]]
        self.assertEqual([(row["status"], row["reasonCode"]) for row in patches],
                         [("exported", "verified"), ("manual", "manualImpMigration"),
                          ("manual", "noAutomaticRule"), ("exported", "verified"),
                          ("manual", "ambiguousImportBinding")])
        self.assertEqual(patches[0]["artifact"], "candidate.diff")
        self.assertEqual(patches[3]["artifact"], "candidate.diff")
        self.assertTrue(all("artifact" not in patches[index] and patches[index]["reason"] for index in (1, 2, 4)))
        self.assertIn(b" old.reload(mod)", diff.read_bytes())
        self.assertIn(b"+_compat_old_util.source_from_cache(path)", diff.read_bytes())
        self.assertNotIn(b"+from importlib import find_module", diff.read_bytes())

    def test_sarif_distinguishes_no_export_from_a_failed_export(self):
        self.source.write_text("import tomllib\nfrom imp import reload\n", encoding="utf-8")
        _, sarif = self.invoke(target="all", format="sarif")
        self.assertEqual(sarif["runs"][0]["results"][0]["properties"]["pythonCompatibility/patch"]["reasonCode"],
                         "unsupportedTarget")
        unchecked = sarif["runs"][-1]["results"][0]["properties"]["pythonCompatibility/patch"]
        self.assertEqual((unchecked["status"], unchecked["reasonCode"]), ("notEvaluated", "patchExportNotRequested"))
        diff = self.root / "unavailable.diff"
        with patch("scripts.audit.check_compatibility._write_patch", side_effect=OSError("disk full")):
            code, sarif = self.invoke("--patch-out", diff, target="3.12", format="sarif")
        failed = sarif["runs"][0]["results"][0]["properties"]["pythonCompatibility/patch"]
        self.assertEqual(code, 2)
        self.assertEqual((failed["status"], failed["reasonCode"]), ("skipped", "exportFailed"))
        self.assertNotIn("artifact", failed)
        self.assertFalse(diff.exists())

    def test_sarif_never_calls_a_conflicting_zip_member_exported(self):
        archive = self.root / "release.zip"
        with ZipFile(archive, "w") as zipped:
            zipped.writestr("pkg/Duplicate.py", "from imp import reload\n")
            zipped.writestr("pkg/duplicate.py", "from imp import reload\n")
            zipped.writestr("pkg/valid.py", "from imp import reload\n")
        diff = self.root / "archive.diff"
        code, sarif = self.invoke("--patch-out", diff, target="3.12", source=archive, format="sarif")
        self.assertEqual(code, 1)
        patches = [row["properties"]["pythonCompatibility/patch"] for row in sarif["runs"][0]["results"]]
        self.assertEqual([row["reasonCode"] for row in patches],
                         ["archiveMemberConflict", "archiveMemberConflict", "verified"])
        self.assertIn(b"--- a/pkg/valid.py", diff.read_bytes())

    def test_ci_summary_reports_new_work_and_hides_old_findings_from_checklist(self):
        self.source.write_text("import asyncore\n", encoding="utf-8")
        self.invoke("--save-snapshot", self.snapshot, target="3.12")
        self.source.write_text("import asyncore\nfrom imp import reload\nfrom imp import find_module\n",
                               encoding="utf-8")
        code, sarif = self.invoke("--against-snapshot", self.snapshot, "--patch-out", self.root / "compatibility.diff",
                                  target="3.12", format="sarif")
        self.assertEqual(code, 1)
        text = render_summary(sarif, "python-compatibility")
        self.assertIn("Cảnh báo mới **2**", text)
        self.assertIn("Đã có trong snapshot **1**", text)
        self.assertIn("Có bản vá **1** · Cần sửa thủ công **1**", text)
        self.assertIn("compatibility.diff", text)
        self.assertIn("| script name.py | 3:1 | 3.12 | PY-IMP-REMOVED | Sửa thủ công |", text)
        self.assertNotIn("PY-ASYNCORE-REMOVED", text)

    def test_ci_summary_limits_preview_and_escapes_paths(self):
        self.source.write_text("from imp import find_module\nfrom imp import load_source\n", encoding="utf-8")
        _, sarif = self.invoke("--patch-out", self.root / "compatibility.diff", target="3.12", format="sarif")
        rows = sarif["runs"][0]["results"]
        rows[0]["locations"][0]["physicalLocation"]["artifactLocation"]["uri"] = "a%7Cb%3Cscript%3E.py"
        rows[1]["baselineState"] = "new"
        preview = render_summary(sarif, "scan", limit=1)
        self.assertIn("| script name.py | 2:1 |", preview)
        self.assertIn("Hiển thị 1/2", preview)
        self.assertNotIn("a\\|b", preview)
        details = render_summary(sarif, "scan")
        self.assertIn(r"a\|b&lt;script&gt;.py", details)
        self.assertNotIn("<script>", details)

    def test_ci_summary_links_original_lines_for_manual_and_exported_findings(self):
        self.source.write_text("from imp import reload\nfrom imp import find_module\n", encoding="utf-8")
        _, sarif = self.invoke("--patch-out", self.root / "compatibility.diff", target="3.12", format="sarif")
        rows = sarif["runs"][0]["results"]
        uri = "pkg/a%20b%28x%29%5B1%5D%23%25%7C%C3%A9.py"
        for row in rows:
            row["locations"][0]["physicalLocation"]["artifactLocation"]["uri"] = uri
        repository = "https://github.com/contributor/fork"
        sha = "a" * 40
        result = render_summary(sarif, "scan", repository_url=repository, head_sha=sha)
        for line in (1, 2):
            self.assertIn(f"[{line}:1]({repository}/blob/{sha}/{uri}#L{line})", result)
        self.assertIn("Có bản vá", result)
        self.assertIn("Sửa thủ công", result)

        self.assertNotIn("/blob/", render_summary(sarif, "scan", repository_url=repository, head_sha="main"))
        rows[0]["locations"][0]["physicalLocation"]["artifactLocation"]["uri"] = "build.zip%21/pkg/source.py"
        rows[1]["locations"][0]["physicalLocation"]["artifactLocation"]["uri"] = "%2E%2E/source.py"
        result = render_summary(sarif, "scan", repository_url=repository, head_sha=sha)
        self.assertNotIn("/blob/", result)

    def test_ci_summary_reports_patch_check_and_only_lists_verified_diff(self):
        self.source.write_text("from imp import reload\n", encoding="utf-8")
        diff = self.root / "compatibility.diff"
        _, sarif = self.invoke("--patch-out", diff, target="3.12", format="sarif")
        check = {"status": "passed", "targets": [
            {"target_version": "3.12", "before_count": 1, "after_count": 0, "introduced": [], "resolved": [{}]},
        ]}
        result = render_summary(sarif, "scan", patch_check=check)
        self.assertIn("compatibility.diff, compatibility-patch-check.json", result)
        self.assertIn("| 3.12 | 1 | 0 | 0 | 1 |", result)

        check = {"status": "regression", "targets": [
            {"target_version": "3.10", "before_count": 0, "after_count": 1, "introduced": [{}], "resolved": []},
        ]}
        result = render_summary(sarif, "scan", patch_check=check)
        self.assertNotIn("compatibility.diff", result)
        self.assertIn("Diff tạo cảnh báo tương thích mới", result)
        self.assertIn("| 3.10 | 0 | 1 | 1 | 0 |", result)

        check = {"status": "error", "errors": [
            {"stage": "apply", "path": "a|b.py", "message": "<mismatch>"},
        ]}
        result = render_summary(sarif, "scan", patch_check=check)
        self.assertNotIn("compatibility.diff", result)
        self.assertIn(r"Áp diff · a\|b.py · &lt;mismatch&gt;", result)

    def test_ci_summary_keeps_sarif_when_patch_report_is_unreadable(self):
        self.source.write_text("from imp import reload\n", encoding="utf-8")
        _, sarif = self.invoke("--patch-out", self.root / "compatibility.diff", target="3.12", format="sarif")
        report = self.root / "compatibility.sarif"
        report.write_text(json.dumps(sarif), encoding="utf-8")
        check = self.root / "broken.json"
        check.write_text('{"status":', encoding="utf-8")
        details = self.root / "summary.md"
        stdout = StringIO()
        with (patch("sys.argv", ["summarize_compatibility", str(report), "--patch-check", str(check),
                                 "--details", str(details)]), contextlib.redirect_stdout(stdout)):
            summarize_cli()
        for result in (stdout.getvalue(), details.read_text(encoding="utf-8")):
            self.assertIn("Chưa có báo cáo kiểm tra diff đọc được", result)
            self.assertIn("compatibility.sarif", result)
            self.assertNotIn("compatibility.diff", result)
