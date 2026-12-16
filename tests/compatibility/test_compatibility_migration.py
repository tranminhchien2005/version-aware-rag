import contextlib
from io import BytesIO, StringIO
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from scripts.audit.check_compatibility import main
from src.core.common import ROOT
from src.compatibility.scanner import scan_compatibility_targets
from src.compatibility.compatibility_archives import scan_uploads
from src.compatibility.compatibility_report import CompatibilityReport


MIGRATION_EXAMPLE = (
    "import random\n"
    "import tomllib\n"
    "from pathlib import Path\n"
    "Path('.').rglob('*', case_sensitive=True)\n"
    "random.shuffle(values, random=callback)\n"
)


def _ids(findings):
    return [finding["rule_id"] for finding in findings]


class CompatibilityMigrationTests(unittest.TestCase):
    def test_one_parse_per_source_and_version_specific_details(self):
        report = CompatibilityReport("3.11", baseline="3.10")
        with patch("src.compatibility.compatibility_report.scan_compatibility_targets",
                   wraps=scan_compatibility_targets) as scan:
            report.add_file("project.py", lambda: MIGRATION_EXAMPLE)
        scan.assert_called_once_with(MIGRATION_EXAMPLE, ("3.10", "3.11"))
        comparison = report.to_dict()["comparison"]
        self.assertEqual((comparison["baseline_version"], comparison["target_version"]), ("3.10", "3.11"))
        self.assertEqual(comparison["counts"], {"introduced": 1, "resolved": 1, "persistent": 1})
        row, = comparison["files"]
        self.assertEqual(row["path"], "project.py")
        self.assertEqual(_ids(row["introduced"]), ["PY-RANDOM-SHUFFLE-RANDOM"])
        self.assertEqual(_ids(row["resolved"]), ["PY-TOMLLIB"])
        self.assertEqual(_ids(row["persistent"]), ["PY-PATH-RGLOB-CASE"])
        self.assertEqual(row["resolved"][0]["target_version"], "3.10")
        self.assertEqual(row["persistent"][0]["target_version"], "3.11")

    def test_positions_distinguish_same_rule_in_different_version_branches(self):
        source = (
            "from pathlib import Path\n"
            "import sys\n"
            "if sys.version_info < (3, 11):\n"
            "    Path('.').glob('*', case_sensitive=True)\n"
            "else:\n"
            "    Path('.').glob('*', case_sensitive=False)\n"
        )
        for baseline, target, expected_lines in (("3.10", "3.11", (6, 4)), ("3.11", "3.10", (4, 6))):
            report = CompatibilityReport(target, baseline=baseline)
            report.add_file("branches.py", lambda: source)
            comparison = report.to_dict()["comparison"]
            row, = comparison["files"]
            self.assertEqual(comparison["counts"], {"introduced": 1, "resolved": 1, "persistent": 0})
            self.assertEqual((row["introduced"][0]["line"], row["resolved"][0]["line"]), expected_lines)

    def test_upload_migration_keeps_each_archive_file_and_partial_errors(self):
        stream = BytesIO()
        with ZipFile(stream, "w") as archive:
            archive.writestr("pkg/first.py", MIGRATION_EXAMPLE)
            archive.writestr("pkg/second.py", MIGRATION_EXAMPLE)
            archive.writestr("pkg/broken.py", "if:")
            archive.writestr("pkg/clean.py", "pass")
        report = scan_uploads([("project.zip", stream.getvalue())], "3.11", baseline="3.10")
        comparison = report["comparison"]
        self.assertEqual(report["files_scanned"], 3)
        self.assertEqual(comparison["counts"], {"introduced": 2, "resolved": 2, "persistent": 2})
        self.assertEqual([row["path"] for row in comparison["files"]],
                         ["project.zip!/pkg/clean.py", "project.zip!/pkg/first.py", "project.zip!/pkg/second.py"])
        self.assertTrue(all(not comparison["files"][0][status] for status in comparison["counts"]))
        self.assertEqual([error["path"] for error in report["errors"]], ["project.zip!/pkg/broken.py"])

    def test_cli_exit_status_checks_new_findings_and_gives_precedence_to_scan_errors(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "migration.py"
            command = [str(path), "--baseline", "3.10", "--target", "3.11", "--format", "json"]
            cases = (
                (MIGRATION_EXAMPLE, [str(path)], 1),
                (MIGRATION_EXAMPLE.split("random.shuffle")[0], [str(path)], 0),
                (MIGRATION_EXAMPLE, [str(path), str(path.with_name("missing.py"))], 2),
            )
            for source, inputs, expected in cases:
                with self.subTest(expected=expected):
                    path.write_text(source, encoding="utf-8")
                    output = StringIO()
                    with contextlib.redirect_stdout(output):
                        self.assertEqual(main([*inputs, *command[1:]]), expected)
                    comparison = json.loads(output.getvalue())["comparison"]
                    self.assertEqual(comparison["counts"]["persistent"], 1)
                    self.assertEqual(comparison["counts"]["introduced"], int(expected != 0))
            text = StringIO()
            with contextlib.redirect_stdout(text):
                self.assertEqual(main(command[:-2]), 1)
            self.assertIn("Phát sinh · 1", text.getvalue())
            self.assertIn("Đã hết · 1", text.getvalue())
            self.assertIn("Còn tồn tại · 1", text.getvalue())

    def test_cli_rejects_comparisons_with_same_or_all_targets(self):
        for target in ("3.10", "all"):
            with self.subTest(target=target), contextlib.redirect_stderr(StringIO()):
                with self.assertRaises(SystemExit) as error:
                    main(["never_read.py", "--baseline", "3.10", "--target", target])
                self.assertEqual(error.exception.code, 2)

    def test_editor_switches_between_migration_results_and_keeps_current_source(self):
        from streamlit.testing.v1 import AppTest

        app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=15).run()
        app.sidebar.radio[0].set_value("Kiểm tra tương thích").run()
        app.text_area[0].input(MIGRATION_EXAMPLE).run()
        app.selectbox[0].set_value("So sánh khi đổi phiên bản").run()
        self.assertFalse(app.exception)
        self.assertEqual([str(metric.value) for metric in app.metric], ["1", "1", "1"])
        self.assertIn("random.shuffle", app.warning[0].value)
        status = next(item for item in app.radio if item.label == "Xem cảnh báo")
        status.set_value("resolved").run()
        self.assertIn("tomllib", app.warning[0].value)
        status = next(item for item in app.radio if item.label == "Xem cảnh báo")
        status.set_value("persistent").run()
        self.assertIn("pathlib.Path.rglob", app.warning[0].value)
        self.assertEqual(app.text_area[0].value, MIGRATION_EXAMPLE)
        self.assertEqual(len(app.get("download_button")), 1)

        stream = BytesIO()
        with ZipFile(stream, "w") as archive:
            archive.writestr("pkg/first.py", MIGRATION_EXAMPLE)
            archive.writestr("pkg/second.py", MIGRATION_EXAMPLE)
        app.file_uploader[0].set_value(("project.zip", stream.getvalue(), "application/zip")).run()
        self.assertEqual([str(metric.value) for metric in app.metric], ["2", "2", "2"])
        files = next(item for item in app.selectbox if item.label == "Xem kết quả theo tệp")
        files.set_value("project.zip!/pkg/second.py").run()
        self.assertIn("project.zip!/pkg/second.py", app.warning[0].value)
        self.assertFalse(app.exception)
