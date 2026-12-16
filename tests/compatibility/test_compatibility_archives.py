import contextlib
import io
import json
from pathlib import Path
import shutil
import stat
import subprocess
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from scripts.audit.check_compatibility import main, scan_paths
from src.core.common import ROOT
from src.compatibility.compatibility_archives import MAX_SOURCE_BYTES, ScanBudget, preview_archive_patch, scan_archive, scan_uploads
from src.compatibility.compatibility_report import CompatibilityReport


def archive(*entries):
    output = io.BytesIO()
    with ZipFile(output, "w", compression=ZIP_DEFLATED) as zipped:
        for name, content in entries:
            zipped.writestr(name, content)
    return output.getvalue()


class CompatibilityArchiveTests(unittest.TestCase):
    def test_matrix_matches_the_same_files_on_disk(self):
        legacy = b"# coding: latin-1\r\nlabel = '\xe9'\r\nimport asyncore\r\n"
        modern = b"raise RuntimeError('DO NOT EXECUTE')\nimport tomllib"
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            zipped = root / "example.zip"
            zipped.write_bytes(archive(("pkg/legacy.py", legacy), ("pkg/modern.py", modern),
                                       (".venv/ignored.py", "if:"), ("__MACOSX/pkg/._legacy.py", "if:"),
                                       ("README.md", "if:")))
            direct = root / "plain"
            direct.mkdir()
            (direct / "legacy.py").write_bytes(legacy)
            (direct / "modern.py").write_bytes(modern)
            zipped_report = scan_paths([zipped, zipped], "all")
            direct_report = scan_paths([direct], "all")
            self.assertFalse(zipped_report["errors"])
            self.assertEqual(zipped_report["files_scanned"], 2)
            self.assertEqual([row["finding_count"] for row in zipped_report["targets"]], [1, 0, 1])
            for zip_row, direct_row in zip(zipped_report["targets"], direct_report["targets"]):
                self.assertEqual([f["findings"] for f in zip_row["files"]],
                                 [f["findings"] for f in direct_row["files"]])
            self.assertEqual(sorted(p.name for p in root.iterdir()), ["example.zip", "plain"])

    def test_malformed_member_and_archive_preserve_other_results(self):
        link = ZipInfo("pkg/link.py")
        link.create_system = 3
        link.external_attr = (stat.S_IFLNK | 0o777) << 16
        data = archive(("pkg/broken.py", "if:"), ("../outside.py", "import tomllib"),
                       ("pkg/good.py", "import tomllib"), (link, "good.py"))
        report = scan_uploads([("project.zip", data), ("invalid.zip", b"broken"),
                               ("direct.py", b"import tomllib")], "3.10")
        self.assertEqual(report["files_scanned"], 2)
        self.assertEqual(report["finding_count"], 2)
        self.assertEqual([row["path"] for row in report["files"]], ["project.zip!/pkg/good.py", "direct.py"])
        errors = {row["path"]: row for row in report["errors"]}
        self.assertEqual(set(errors), {"project.zip!/../outside.py", "project.zip!/pkg/broken.py", "invalid.zip"})
        self.assertEqual(errors["project.zip!/pkg/broken.py"]["line"], 1)

    def test_upload_limits_keep_the_results_already_scanned(self):
        data = archive(("a-too-large.py", b"#" * (MAX_SOURCE_BYTES + 1)),
                       ("b-fits.py", b"import tomllib"), ("c-exceeds-total.py", b"# content too long"))
        report = CompatibilityReport("3.10")
        scan_archive(report, "project.zip", io.BytesIO(data), len(data),
                     budget=ScanBudget(files_left=3, bytes_left=len(b"import tomllib")))
        result = report.to_dict()
        self.assertEqual(result["files_scanned"], 1)
        self.assertEqual(result["finding_count"], 1)
        self.assertIn("1 MiB", result["errors"][0]["message"])
        self.assertIn("20 MiB", result["errors"][1]["message"])
        limited = CompatibilityReport("3.10")
        scan_archive(limited, "project.zip", io.BytesIO(data), len(data),
                     budget=ScanBudget(files_left=2))
        self.assertEqual(limited.to_dict()["files_scanned"], 1)
        self.assertIn("200 tệp Python", limited.to_dict()["errors"][1]["message"])

    def test_uploads_with_the_same_name_have_distinct_report_paths(self):
        report = scan_uploads([("x (2).py", b"import tomllib"), ("x.py", b""),
                               ("dir/x.py", b"import tomllib"), ("x.py", b"")], "3.10")
        self.assertEqual([row["path"] for row in report["files"]],
                         ["x (2).py", "x.py", "x (3).py", "x (4).py"])

    def test_cli_archive_exit_code_and_partial_json(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "example.zip"
            path.write_bytes(archive(("module.py", "import tomllib"), ("syntax.py", "def :")))
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                self.assertEqual(main([str(path), "--target", "all", "--format", "json"]), 2)
            report = json.loads(output.getvalue())
            self.assertEqual([row["finding_count"] for row in report["targets"]], [1, 0, 0])
            self.assertTrue(report["errors"][0]["path"].endswith("example.zip!/syntax.py"))

    def test_streamlit_uploads_view_files_by_version_and_download_report(self):
        from streamlit.testing.v1 import AppTest

        data = archive(("pkg/modern.py", "import tomllib"), ("pkg/broken.py", "if:"))
        app = AppTest.from_file(str(ROOT / "app.py")).run()
        app.sidebar.radio[0].set_value("Kiểm tra tương thích").run()
        app.selectbox[0].set_value("So sánh 3 phiên bản").run()
        with patch("src.ui.compatibility_ui.lookup_sources") as lookup:
            lookup.return_value = {"status": "ready", "evidence": []}
            app.file_uploader[0].set_value([("project.zip", data, "application/zip"),
                                           ("legacy.py", b"import asyncore", "text/x-python")]).run()
            self.assertFalse(app.exception)
            self.assertEqual([str(metric.value) for metric in app.metric], ["1", "0", "1"])
            self.assertEqual(len(app.get("download_button")), 1)
            self.assertIn("project.zip!/pkg/broken.py", app.error[0].value)
            files = next(item for item in app.selectbox if item.label == "Xem kết quả theo tệp")
            files.set_value("project.zip!/pkg/modern.py").run()
            self.assertIn("tomllib", app.warning[0].value)
            self.assertIn("project.zip!/pkg/modern.py", app.warning[0].value)
            detail = next(item for item in app.radio if item.label == "Xem chi tiết phiên bản")
            detail.set_value("3.12").run()
            self.assertFalse(app.warning)
            next(item for item in app.selectbox if item.label == "Xem kết quả theo tệp").set_value("legacy.py").run()
            self.assertIn("asyncore", app.warning[0].value)
            self.assertFalse(app.exception)
            lookup.assert_not_called()
            app.button[0].click().run()
            self.assertEqual(lookup.call_args.args[:3], ("asyncore trong Python 3.11", ["3.11"], "B"))
            self.assertFalse(app.exception)

    @unittest.skipUnless(shutil.which("git"), "Git required to validate a downloadable diff")
    def test_archive_diff_applies_to_original_bom_latin1_and_crlf_bytes(self):
        originals = {
            "pkg/script file.py": (b"# coding: latin-1\r\n"
                                   b"from imp import reload, cache_from_source  # caf\xe9\r\n"),
            "settings.py": b"\xef\xbb\xbffrom configparser import SafeConfigParser",
            "manual.py": b"from imp import find_module\n",
        }
        members = {}
        report = scan_uploads([("release.zip", archive(*originals.items()))], "3.12", archive_members=members)
        files = {row["path"]: row["findings"] for row in report["files"]}
        preview = preview_archive_patch("release.zip", members["release.zip"], files, report["errors"], "3.12")
        self.assertEqual((preview.files_changed, preview.before_count, preview.after_count), (2, 3, 1))
        self.assertIn(b"caf\xe9\r\n", preview.diff)
        self.assertIn(b"+\xef\xbb\xbffrom configparser import ConfigParser as SafeConfigParser", preview.diff)
        self.assertNotIn(b"a/manual.py", preview.diff)
        self.assertIn("caf\u00e9", preview.display_diff)

        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for name, original in originals.items():
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(original)
            for flags in (["--check"], []):
                subprocess.run(["git", "-C", str(root), "apply", "--whitespace=nowarn", *flags, "-"],
                               input=preview.diff, check=True, capture_output=True)
            self.assertEqual((root / "pkg/script file.py").read_bytes(),
                             b"# coding: latin-1\r\nfrom importlib import reload\r\n"
                             b"from importlib.util import cache_from_source  # caf\xe9\r\n")
            self.assertEqual((root / "settings.py").read_bytes(),
                             b"\xef\xbb\xbffrom configparser import ConfigParser as SafeConfigParser")
            self.assertEqual((root / "manual.py").read_bytes(), originals["manual.py"])

    def test_archive_diff_skips_duplicate_unsafe_and_failed_entries_individually(self):
        content = "from imp import reload\n"
        data = archive(("good.py", content), ("duplicates/same.py", content), ("duplicates/./same.py", content),
                       ("pkg/Mixed.py", content), ("pkg/mixed.py", content), ("bad.py", "if:"),
                       ("nested/../escaped.py", content))
        members = {}
        report = scan_uploads([("release.zip", data)], "3.12", archive_members=members)
        files = {row["path"]: row["findings"] for row in report["files"]}
        preview = preview_archive_patch("release.zip", members["release.zip"], files, report["errors"], "3.12")
        self.assertEqual((preview.files_changed, preview.before_count, preview.after_count), (1, 4, 3))
        self.assertIn(b"--- a/good.py", preview.diff)
        for path in (b"same.py", b"Mixed.py", b"mixed.py", b"bad.py", b"escaped.py"):
            self.assertNotIn(path, preview.diff)

    def test_streamlit_downloads_one_archive_diff_with_separate_archive_paths(self):
        from streamlit.testing.v1 import AppTest

        first = archive(("pkg/main.py", "from imp import reload, cache_from_source\n"),
                        ("pkg/options.py", "from configparser import SafeConfigParser\n"))
        second = archive(("pkg/main.py", "from imp import source_from_cache\n"))
        app = AppTest.from_file(str(ROOT / "app.py")).run()
        app.sidebar.radio[0].set_value("Kiểm tra tương thích").run()
        app.selectbox[0].set_value("3.12").run()
        app.file_uploader[0].set_value([("release.zip", first, "application/zip"),
                                       ("release.zip", second, "application/zip")]).run()
        next(box for box in app.checkbox if box.label == "Xem trước bản vá gộp cho ZIP").check().run()
        self.assertFalse(app.exception)
        self.assertTrue(any("2 tệp có bản vá" in line.value and "2 xuống 0" in line.value for line in app.caption))
        self.assertTrue(any("+from importlib.util import cache_from_source" in code.value
                            and "+from configparser import ConfigParser" in code.value for code in app.code))
        self.assertEqual(len(app.get("download_button")), 2)
        next(box for box in app.selectbox if box.label == "ZIP cần xem bản vá").set_value("release (2).zip").run()
        self.assertFalse(app.exception)
        self.assertTrue(any("1 tệp có bản vá" in line.value and "1 xuống 0" in line.value for line in app.caption))
        self.assertTrue(any("+from importlib.util import source_from_cache" in code.value for code in app.code))
        self.assertFalse(any("+from configparser import ConfigParser" in code.value for code in app.code))
