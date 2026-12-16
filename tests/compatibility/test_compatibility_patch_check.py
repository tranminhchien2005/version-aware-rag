import contextlib
from io import BytesIO, StringIO
import json
import os
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from scripts.audit.check_compatibility import main
from src.core.common import ROOT
from src.compatibility.compatibility_patch import encoded_patch_diff
from src.compatibility.compatibility_patch_check import check_uploaded_patch
from src.compatibility.compatibility_plan import load_patch_plan, match_patch_plan


@unittest.skipUnless(shutil.which("git"), "Git is required to check a diff")
class CompatibilityPatchCheckTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.source = self.root / "script name.py"
        self.diff = self.root / "migration.diff"

    def invoke(self, source=None, *args):
        stdout = StringIO()
        with contextlib.redirect_stdout(stdout):
            code = main([str(source or self.root), "--root", str(self.root), "--check-patch", str(self.diff),
                         "--format", "json", *args])
        return code, json.loads(stdout.getvalue())

    def write_diff(self, original, revised):
        self.source.write_bytes(original)
        self.diff.write_bytes(encoded_patch_diff(original, revised, self.source.name))

    def cli_plan(self, source):
        output = StringIO()
        with contextlib.redirect_stdout(output):
            code = main([str(source), "--root", str(self.root), "--target", "3.12", "--patch-plan", "--format", "json"])
        self.assertEqual(code, 1)
        return json.loads(output.getvalue())

    def test_streamlit_imports_plan_then_rechecks_only_selected_fixes(self):
        from streamlit.testing.v1 import AppTest

        original = (b"from imp import reload\nfrom imp import find_module\n"
                    b"from configparser import SafeConfigParser\n")
        self.source.write_bytes(original)
        plan = json.dumps(self.cli_plan(self.source)).encode()
        app = AppTest.from_file(str(ROOT / "app.py")).run()
        app.sidebar.radio[0].set_value("Kiểm tra tương thích").run()
        app.file_uploader[0].set_value([(self.source.name, original, "text/x-python")]).run()
        app.file_uploader(key="compatibility_patch_plan_upload").set_value(("plan.json", plan, "application/json")).run()
        self.assertFalse(app.exception)
        self.assertEqual(app.dataframe[0].value["Kế hoạch"].tolist(), ["Sẵn sàng xuất", "Sửa thủ công", "Sẵn sàng xuất"])
        self.assertTrue(any(item.proto.label == "Tải danh sách sửa thủ công (.csv)" for item in app.get("download_button")))
        app.selectbox(key="compatibility_imported_plan_filter").set_value("Có thể chọn").run()
        self.assertEqual(app.dataframe[0].value["Dòng"].tolist(), [1, 3])
        app.multiselect[0].set_value([f"{self.source.name}:3:1 · PY-CONFIGPARSER-SAFE"]).run()
        self.assertTrue(any("+from configparser import ConfigParser" in item.value for item in app.code))
        self.assertFalse(any("+from importlib import reload" in item.value for item in app.code))
        next(button for button in app.button if button.label == "Kiểm tra bản vá vừa tạo").click().run(timeout=12)
        self.assertFalse(app.exception)
        self.assertEqual(app.dataframe[1].value["Đã xử lý"].tolist(), [0, 0, 1])

        app.file_uploader[0].set_value([(self.source.name, original + b"# changed\n", "text/x-python")]).run()
        app.selectbox(key="compatibility_imported_plan_filter").set_value("Tất cả").run()
        self.assertFalse(app.exception)
        self.assertFalse(app.multiselect)
        self.assertFalse(app.success)
        self.assertIn("Mã nguồn đã thay đổi sau khi lập kế hoạch", app.dataframe[0].value["Đối chiếu nguồn"].tolist())

    def test_legacy_zip_plan_requires_a_live_match_at_the_same_expression(self):
        from streamlit.testing.v1 import AppTest

        original = b"from imp import reload\n"
        archive = self.root / "release.zip"
        member = "pkg/module.py"
        with ZipFile(archive, "w") as zipped:
            zipped.writestr(member, original)
        legacy = self.cli_plan(archive)
        entry, = legacy["patch"]["findings"]
        self.assertTrue(entry.pop("source_sha256"))
        entries = load_patch_plan(json.dumps(legacy).encode())
        live = {f"other.zip!/{member}": [{"rule_id": "PY-IMP-REMOVED", "line": 1, "column": 1,
                                         "expression": "from imp import reload"}]}
        _, match, detail = next(match_patch_plan(entries, {member: original}, live, archive_name="other.zip"))
        self.assertEqual(match, (f"other.zip!/{member}", ("PY-IMP-REMOVED", 1, 1)))
        self.assertEqual(detail, "Khớp biểu thức trong kế hoạch cũ")

        app = AppTest.from_file(str(ROOT / "app.py")).run()
        app.sidebar.radio[0].set_value("Kiểm tra tương thích").run()
        app.file_uploader[0].set_value([("other.zip", archive.read_bytes(), "application/zip")]).run()
        plan_file = ("legacy.json", json.dumps(legacy).encode(), "application/json")
        app.file_uploader(key="compatibility_patch_plan_upload").set_value(plan_file).run(timeout=10)
        app.multiselect[0].set_value([f"{member}:1:1 · PY-IMP-REMOVED"]).run()
        self.assertFalse(app.exception)
        self.assertTrue(any(f"--- a/{member}" in item.value for item in app.code))

        live[f"other.zip!/{member}"][0]["expression"] = "from imp import cache_from_source"
        _, match, _ = next(match_patch_plan(entries, {member: b"from imp import cache_from_source\n"},
                                            live, archive_name="other.zip"))
        self.assertIsNone(match)

    def test_streamlit_shows_trends_for_the_selected_version_and_rule(self):
        from streamlit.testing.v1 import AppTest

        trend = {"targets": ["3.10", "3.12"], "runs": [
            {"run_number": 11, "run_id": 1011, "counts": {"3.10": {"PY-TOMLLIB": 1}, "3.12": {"PY-IMP-REMOVED": 2}}},
            {"run_number": 13, "run_id": 1013, "counts": {"3.10": {}, "3.12": {"PY-ASYNCORE-REMOVED": 3}}},
            {"run_number": 17, "run_id": 1017, "counts": {"3.10": {"PY-TOMLLIB": 4}, "3.12": {}}},
        ]}
        app = AppTest.from_file(str(ROOT / "app.py")).run()
        app.sidebar.radio[0].set_value("Kiểm tra tương thích").run()
        artifact = ("compatibility-trend.json", json.dumps(trend).encode("utf-8"), "application/json")
        app.file_uploader(key="compatibility_trend_upload").set_value(artifact).run(timeout=12)
        self.assertFalse(app.exception)
        self.assertEqual(app.dataframe[0].value["Cảnh báo"].tolist(), [2, 3, 0])
        next(widget for widget in app.selectbox if widget.label == "Quy tắc trong báo cáo").set_value("PY-IMP-REMOVED").run()
        self.assertEqual(app.dataframe[0].value["Cảnh báo"].tolist(), [2, 0, 0])
        next(widget for widget in app.selectbox if widget.label == "Python trong báo cáo").set_value("3.10").run()
        self.assertEqual(app.dataframe[0].value["Lượt workflow"].tolist(), [11, 13, 17])
        self.assertEqual(app.dataframe[0].value["Cảnh báo"].tolist(), [1, 0, 4])

        updated = {"targets": ["3.12"], "runs": [
            {"run_number": 19, "run_id": 1019, "counts": {"3.12": {"PY-ASYNCORE-REMOVED": 1}}},
        ]}
        artifact = ("compatibility-trend.json", json.dumps(updated).encode("utf-8"), "application/json")
        app.file_uploader(key="compatibility_trend_upload").set_value(artifact).run()
        self.assertFalse(app.exception)
        self.assertEqual(app.dataframe[0].value["Cảnh báo"].tolist(), [1])

    def test_rejects_ambiguous_uploads_and_unsafe_names_before_applying(self):
        original = b"from imp import reload\n"
        diff = encoded_patch_diff(original, b"from importlib import reload\n", "module.py")
        inputs = ([("../module.py", original)], [("module.py", original), ("Module.py", original)],
                  [("source.zip", b""), ("module.py", original)])
        for sources in inputs:
            with self.subTest(sources=sources):
                report = check_uploaded_patch("migration.diff", diff, sources)
                self.assertEqual((report["status"], report["applies"]), ("error", False))
                self.assertEqual(report["errors"][0]["stage"], "input")

    def test_checks_multiple_uploaded_python_files_using_their_original_bytes(self):
        original = b"\xef\xbb\xbffrom imp import reload\r\n"
        fixed = b"\xef\xbb\xbffrom importlib import reload\r\n"
        diff = encoded_patch_diff(original, fixed, "main source.py")
        report = check_uploaded_patch("migration.diff", diff, [("main source.py", original), ("util.py", b"pass\n")])
        self.assertEqual((report["status"], report["files_checked"]), ("passed", 2))
        self.assertEqual(report["patched_files"], ["main source.py"])
        self.assertEqual(report["targets"][-1]["resolved"][0]["rule_id"], "PY-IMP-REMOVED")

    def test_streamlit_checks_editor_and_hides_result_after_source_changes(self):
        from streamlit.testing.v1 import AppTest

        original = "from imp import reload\n"
        diff = encoded_patch_diff(original.encode(), b"from importlib import reload\n", "rglob_case.py")
        app = AppTest.from_file(str(ROOT / "app.py")).run()
        app.sidebar.radio[0].set_value("Kiểm tra tương thích").run()
        app.text_area[0].set_value(original).run()
        app.file_uploader[1].set_value(("update.diff", diff, "text/x-diff")).run()
        app.button(key="compatibility_patch_check_run").click().run()
        self.assertFalse(app.exception)
        self.assertTrue(any("Diff áp được" in item.value for item in app.success))
        self.assertEqual(app.dataframe[0].value["Đã xử lý"].tolist(), [0, 0, 1])

        app.text_area[0].set_value("pass\n").run()
        self.assertFalse(app.dataframe)
        self.assertFalse(app.success)
        app.button(key="compatibility_patch_check_run").click().run()
        self.assertFalse(app.exception)
        self.assertTrue(any("Áp diff · update.diff" in item.value for item in app.error))

    def test_streamlit_checks_zip_and_displays_new_findings_on_an_older_python(self):
        from streamlit.testing.v1 import AppTest

        original = b"from imp import reload\n"
        stream = BytesIO()
        with ZipFile(stream, "w") as archive:
            archive.writestr("pkg/module.py", original)
        diff = encoded_patch_diff(original, b"import tomllib\n", "pkg/module.py")
        app = AppTest.from_file(str(ROOT / "app.py")).run()
        app.sidebar.radio[0].set_value("Kiểm tra tương thích").run()
        app.file_uploader[0].set_value([("project.zip", stream.getvalue(), "application/zip")]).run()
        app.file_uploader[1].set_value(("update.diff", diff, "text/x-diff")).run()
        app.button(key="compatibility_patch_check_run").click().run()
        self.assertFalse(app.exception)
        self.assertTrue(any("tạo cảnh báo tương thích mới" in item.value for item in app.warning))
        self.assertEqual(app.dataframe[0].value["Mới"].tolist(), [1, 0, 0])
        self.assertIn("pkg/module.py", app.dataframe[1].value["Tệp"].tolist())

    def test_streamlit_generates_and_checks_only_the_selected_editor_warning(self):
        from streamlit.testing.v1 import AppTest

        app = AppTest.from_file(str(ROOT / "app.py")).run()
        app.sidebar.radio[0].set_value("Kiểm tra tương thích").run()
        app.selectbox[0].set_value("3.12").run()
        app.text_area[0].set_value("from imp import reload\nfrom configparser import SafeConfigParser\n").run()
        app.checkbox(key="compatibility_editor_patch_selection").check().run()
        next(radio for radio in app.radio if radio.label == "Phạm vi bản vá").set_value("Theo cảnh báo").run()
        app.multiselect[0].set_value(["rglob_case.py:2:1 · PY-CONFIGPARSER-SAFE"]).run()
        self.assertFalse(app.exception)
        self.assertTrue(any("+from configparser import ConfigParser" in code.value for code in app.code))
        self.assertFalse(any("+from importlib import reload" in code.value for code in app.code))
        next(button for button in app.button if button.label == "Kiểm tra bản vá vừa tạo").click().run()
        self.assertFalse(app.exception)
        matrix = app.dataframe[0].value
        self.assertEqual(matrix["Trước"].tolist(), [0, 0, 2])
        self.assertEqual(matrix["Sau"].tolist(), [0, 0, 1])
        app.multiselect[0].set_value([]).run()
        self.assertFalse(app.dataframe)

    def test_streamlit_explains_unpatched_findings_with_and_without_a_partial_diff(self):
        from streamlit.testing.v1 import AppTest

        app = AppTest.from_file(str(ROOT / "app.py")).run()
        app.sidebar.radio[0].set_value("Kiểm tra tương thích").run()
        app.selectbox[0].set_value("3.12").run()
        app.text_area[0].set_value("from imp import reload\nfrom imp import find_module\nimport imp as unused\n").run()
        app.checkbox(key="compatibility_editor_patch_selection").check().run()
        self.assertFalse(app.exception)
        failures = app.dataframe[0].value
        self.assertEqual(failures["Dòng"].tolist(), [2, 3])
        self.assertIn("chuyển đổi thủ công", failures["Lý do"].iloc[0])
        self.assertIn("Chưa tìm thấy cách dùng imp", failures["Lý do"].iloc[1])
        self.assertTrue(any("+from importlib import reload" in code.value for code in app.code))

        next(radio for radio in app.radio if radio.label == "Phạm vi bản vá").set_value("Theo cảnh báo").run()
        app.multiselect[0].set_value(["rglob_case.py:2:1 · PY-IMP-REMOVED"]).run()
        self.assertFalse(app.exception)
        self.assertEqual(app.dataframe[0].value["Dòng"].tolist(), [2])
        self.assertFalse(any("+from importlib import reload" in code.value for code in app.code))

    def test_check_patch_honors_manifest_and_does_not_scan_unrelated_files(self):
        self.write_diff(b"from imp import reload\n", b"from importlib import reload\n")
        (self.root / "outside.py").write_text("if:", encoding="utf-8")
        manifest = self.root / "paths"
        manifest.write_bytes(f"{self.source.name}\0missing.py\0".encode("utf-8"))
        stdout = StringIO()
        with contextlib.redirect_stdout(stdout):
            code = main(["--paths-from", str(manifest), "--root", str(self.root), "--check-patch", str(self.diff),
                         "--format", "json"])
        report = json.loads(stdout.getvalue())
        self.assertEqual((code, report["status"], report["files_checked"]), (0, "passed", 1))
        self.assertEqual(report["patched_files"], [self.source.name])

    def test_streamlit_checks_a_diff_for_only_one_file_of_a_zip(self):
        from streamlit.testing.v1 import AppTest

        stream = BytesIO()
        with ZipFile(stream, "w") as archive:
            archive.writestr("pkg/main.py", b"from imp import reload\r\n")
            archive.writestr("pkg/other.py", b"from imp import cache_from_source\n")
        app = AppTest.from_file(str(ROOT / "app.py")).run()
        app.sidebar.radio[0].set_value("Kiểm tra tương thích").run()
        app.selectbox[0].set_value("3.12").run()
        app.file_uploader[0].set_value([("project.zip", stream.getvalue(), "application/zip")]).run()
        app.checkbox(key="patch_archive_preview").check().run()
        next(radio for radio in app.radio if radio.label == "Phạm vi bản vá").set_value("Theo tệp").run()
        app.multiselect[0].set_value(["project.zip!/pkg/main.py"]).run()
        next(button for button in app.button if button.label == "Kiểm tra bản vá vừa tạo").click().run(timeout=12)
        self.assertFalse(app.exception)
        self.assertTrue(any("Diff áp được" in item.value for item in app.success))
        self.assertTrue(any("--- a/pkg/main.py" in code.value for code in app.code))
        self.assertFalse(any("--- a/pkg/other.py" in code.value for code in app.code))
        self.assertEqual(app.dataframe[1].value["Tệp"].tolist(), ["pkg/main.py"])

    def test_streamlit_generates_a_filtered_diff_for_uploaded_python_files(self):
        from streamlit.testing.v1 import AppTest

        app = AppTest.from_file(str(ROOT / "app.py")).run()
        app.sidebar.radio[0].set_value("Kiểm tra tương thích").run()
        app.selectbox[0].set_value("3.12").run()
        app.file_uploader[0].set_value([("main source.py", b"\xef\xbb\xbffrom imp import reload\r\n", "text/x-python"),
                                       ("other.py", b"from imp import reload\n", "text/x-python")]).run()
        app.checkbox(key="compatibility_loose_patch_selection").check().run()
        next(radio for radio in app.radio if radio.label == "Phạm vi bản vá").set_value("Theo tệp").run()
        app.multiselect[0].set_value(["main source.py"]).run()
        next(button for button in app.button if button.label == "Kiểm tra bản vá vừa tạo").click().run()
        self.assertFalse(app.exception)
        self.assertTrue(any("Đã quét 2 tệp Python · diff sửa 1 tệp" in item.value for item in app.caption))
        self.assertEqual(app.dataframe[1].value["Tệp"].tolist(), ["main source.py"])

    def test_generated_patch_passes_all_targets_without_writing_sources(self):
        original = b"\xef\xbb\xbffrom imp import reload\r\n"
        self.source.write_bytes(original)
        with contextlib.redirect_stdout(StringIO()):
            code = main([str(self.source), "--target", "3.12", "--root", str(self.root),
                         "--patch-out", str(self.diff)])
        self.assertEqual(code, 1)
        with patch.dict(os.environ, {"GIT_WORK_TREE": str(self.root), "GIT_DIR": str(self.root / "nonexistent")}):
            code, report = self.invoke()
        self.assertEqual((code, report["status"], report["applies"]), (0, "passed", True))
        self.assertEqual(report["patched_files"], [self.source.name])
        self.assertEqual([(row["target_version"], row["before_count"], row["after_count"])
                          for row in report["targets"]], [("3.10", 0, 0), ("3.11", 0, 0), ("3.12", 1, 0)])
        self.assertEqual(report["targets"][-1]["resolved"][0]["rule_id"], "PY-IMP-REMOVED")
        self.assertEqual(self.source.read_bytes(), original)

    def test_regression_on_an_older_target_blocks_patch_even_if_312_is_clean(self):
        original = b"from imp import reload\n"
        self.write_diff(original, b"import tomllib\n")
        code, report = self.invoke()
        self.assertEqual((code, report["status"], report["applies"]), (1, "regression", True))
        old, _, new = report["targets"]
        self.assertEqual(old["introduced"][0]["rule_id"], "PY-TOMLLIB")
        self.assertEqual(old["introduced"][0]["path"], self.source.name)
        self.assertEqual(new["resolved"][0]["rule_id"], "PY-IMP-REMOVED")
        self.assertEqual(self.source.read_bytes(), original)

    def test_line_shift_keeps_warning_persistent(self):
        original = b"from imp import reload\n"
        self.write_diff(original, b"# context\nfrom imp import reload\n")
        code, report = self.invoke()
        self.assertEqual(code, 0)
        self.assertEqual(report["targets"][-1]["persistent"][0]["line"], 2)
        self.assertFalse(report["targets"][-1]["introduced"])

    def test_stale_diff_and_syntax_error_are_reported_without_writing_sources(self):
        original = b"from imp import reload\n"
        self.write_diff(original, b"if:\n")
        code, report = self.invoke()
        self.assertEqual((code, report["applies"], report["errors"][0]["stage"]), (2, True, "after"))
        self.assertEqual(report["errors"][0]["path"], self.source.name)
        self.assertEqual(self.source.read_bytes(), original)
        changed = b"pass  # changed since diff was prepared\n"
        self.source.write_bytes(changed)
        code, report = self.invoke()
        self.assertEqual((code, report["applies"], report["errors"][0]["stage"]), (2, False, "apply"))
        self.assertEqual(self.source.read_bytes(), changed)

    def test_paths_outside_scan_scope_and_new_files_are_rejected(self):
        self.source.write_bytes(b"pass\n")
        unrelated = self.root / "unrelated.py"
        unrelated.write_bytes(b"pass\n")
        forbidden = (
            encoded_patch_diff(b"pass\n", b"import tomllib\n", unrelated.name),
            b"--- /dev/null\n+++ b/added.py\n@@ -0,0 +1 @@\n+pass\n",
        )
        for diff in forbidden:
            self.diff.write_bytes(diff)
            code, report = self.invoke(self.source)
            self.assertEqual((code, report["applies"]), (2, False))
            self.assertEqual(unrelated.read_bytes(), b"pass\n")
            self.assertFalse((self.root / "added.py").exists())

    def test_zip_patch_checks_unpacked_paths_using_original_bytes(self):
        archive = self.root / "project.zip"
        original = b"from imp import reload\r\n"
        member = "pkg/some file.py"
        with ZipFile(archive, "w") as zipped:
            zipped.writestr(member, original)
        self.diff.write_bytes(encoded_patch_diff(original, b"from importlib import reload\r\n", member))
        code, report = self.invoke(archive)
        self.assertEqual((code, report["patched_files"]), (0, [member]))
        self.assertEqual(report["targets"][-1]["resolved"][0]["path"], member)
        with ZipFile(archive) as zipped:
            self.assertEqual(zipped.read(member), original)
