"""Exercise upgrade hints and preview edits for the removed imp module."""
from io import BytesIO
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from src.core.common import ROOT
from src.compatibility.scanner import scan_compatibility
from src.compatibility.compatibility_archives import scan_uploads
from src.compatibility.compatibility_patch import IMP_RULE, imp_question_operations, preview_file_patch, preview_patch


def first_imp(source):
    return next(item.to_dict() for item in scan_compatibility(source, "3.12") if item.rule_id == IMP_RULE)


class ImpPreviewTests(unittest.TestCase):
    def test_documented_import_replacements_preserve_local_bindings_and_comments(self):
        cases = (
            ("from imp import reload as again  # giữ tên\nagain(mod)\n",
             "+from importlib import reload as again  # giữ tên"),
            ("import imp as again\ndef run(mod):\n    return again.reload(mod)\n", "+import importlib as again"),
            ("import imp\nresult = imp.reload(mod)\n", "+import importlib as imp"),
            ("from imp import (\r\n    cache_from_source as cache,\r\n    source_from_cache,\r\n)\r\n",
             "+from importlib.util import (\r\n"),
            ("import imp as paths\npaths.cache_from_source('demo.py')\npaths.source_from_cache(name)",
             "+import importlib.util as paths"),
        )
        for source, changed in cases:
            with self.subTest(source=source):
                result = preview_patch(source, first_imp(source), "3.12", "demo script.py")
                self.assertIn(changed, result.diff)
                self.assertEqual((result.before_count, result.after_count), (1, 0))
                if not source.endswith("\n"):
                    self.assertIn("\\ No newline at end of file", result.diff)

    def test_unsupported_or_ambiguous_bindings_never_produce_a_patch(self):
        cases = (
            "from imp import find_module\n",
            "from imp import *\n",
            "from imp import reload, find_module\n",
            "import imp, os\nimp.reload(mod)\n",
            "import imp as old\nold.reload(mod)\nold.find_module('os')\n",
            "import imp as old\nold.reload(mod)\nold.cache_from_source(path)\nrun(old)\n",
            "import imp as old\nold.reload(mod)\nglobals()['old']\n",
            "import imp as old\nold.reload(mod)\ndef nested(old):\n    return old.reload(mod)\n",
            "import imp as old\nold.reload(mod)\nold.cache_from_source(path)\nold = other\n",
            "import imp as old\nold.reload = custom\n",
            "import imp as __old\nold = __old.reload(mod)\n"
            "class Example:\n    value = __old.cache_from_source(path)\n",
            "def f():\n    import imp as old\n    return old.reload(mod)\n",
        )
        for source in cases:
            with self.subTest(source=source):
                self.assertIsNone(preview_patch(source, first_imp(source), "3.12", "demo.py"))

    def test_split_mixed_import_preserves_binding_order_comments_and_line_endings(self):
        source = ("from imp import (  # gốc\r\n"
                  "    reload as run,  # nạp lại\r\n"
                  "    # đường dẫn cache\r\n"
                  "    cache_from_source as cache,\r\n"
                  "    source_from_cache,\r\n"
                  "    reload as cache,\r\n"
                  ")  # cuối\r\n")
        expected = ("from importlib import (  # gốc\r\n"
                    "    reload as run,  # nạp lại\r\n"
                    ")\r\n"
                    "from importlib.util import (\r\n"
                    "    # đường dẫn cache\r\n"
                    "    cache_from_source as cache,\r\n"
                    "    source_from_cache,\r\n"
                    ")\r\n"
                    "from importlib import (\r\n"
                    "    reload as cache,\r\n"
                    ")  # cuối\r\n")
        preview = preview_patch(source, first_imp(source), "3.12", "demo.py")
        self.assertEqual(preview.updated_source, expected)
        self.assertEqual((preview.before_count, preview.after_count), (1, 0))

    def test_mixed_module_alias_rewrites_only_references_for_the_second_module(self):
        source = ("_compat_old_util = 1\r\nimport imp as old\r\n"
                  "def use():\r\n    _compat_old_util_2 = 2\r\n"
                  "    return old.reload(mod), old.cache_from_source(path), old.source_from_cache(cache)\r\n"
                  "note = 'old.cache_from_source'  # old.source_from_cache stays here\r\n")
        preview = preview_patch(source, first_imp(source), "3.12", "demo.py")
        self.assertEqual((preview.before_count, preview.after_count), (1, 0))
        self.assertIn("import importlib as old\r\nimport importlib.util as _compat_old_util_3\r\n",
                      preview.updated_source)
        self.assertIn("old.reload(mod), _compat_old_util_3.cache_from_source(path), "
                      "_compat_old_util_3.source_from_cache(cache)", preview.updated_source)
        self.assertIn("note = 'old.cache_from_source'  # old.source_from_cache stays here", preview.updated_source)

    def test_whole_file_keeps_generated_aliases_distinct(self):
        source = ("import imp as one; import imp as two\n"
                  "one.reload(module); one.cache_from_source(path)\n"
                  "two.reload(module); two.source_from_cache(path)\n")
        preview = preview_file_patch(source, "3.12", "demo.py")
        self.assertEqual((preview.before_count, preview.after_count), (2, 0))
        self.assertIn("_compat_one_util.cache_from_source(path)", preview.updated_source)
        self.assertIn("_compat_two_util.source_from_cache(path)", preview.updated_source)

    def test_patches_route_debug_fstrings_with_rewritten_references_to_manual(self):
        cases = (
            ("import imp\nagain = imp.reload\n", "imp.cache_from_source('demo.py')",
             "_compat_imp_util.cache_from_source('demo.py')"),
            ("import configparser\n", "configparser.SafeConfigParser", "configparser.ConfigParser"),
            ("import configparser as from\u0301\n", "from\u0301.SafeConfigParser", "from\u0301.ConfigParser"),
        )
        for imports, reference, replacement in cases:
            for field in ("{" + reference + "=}", "{" + reference + " = !s:>12}",
                          "{42:{" + reference + "=}}"):
                with self.subTest(field=field):
                    source = imports + f'label = f"label: {field}"\n'
                    finding, = scan_compatibility(source, "3.12")
                    decisions = {}
                    self.assertIsNone(preview_patch(source, finding.to_dict(), "3.12", "demo.py"))
                    self.assertIsNone(preview_file_patch(source, "3.12", "demo.py", decisions=decisions))
                    self.assertEqual(decisions, {
                        (finding.rule_id, finding.line, finding.column): "debugFStringLabelChanged",
                    })

            with self.subTest(reference=reference):
                source = imports + f'label = f"label={{{reference}!s}}"\n'
                preview = preview_file_patch(source, "3.12", "demo.py")
                self.assertIn(f'label = f"label={{{replacement}!s}}"', preview.updated_source)

    def test_file_preview_keeps_independent_patch_when_debug_fstring_requires_manual_work(self):
        source = ("import imp\nagain = imp.reload\n"
                  "label = f'{imp.cache_from_source(path)=}'\n"
                  "from configparser import SafeConfigParser\n")
        decisions = {}
        preview = preview_file_patch(source, "3.12", "demo.py", decisions=decisions)
        self.assertEqual((preview.before_count, preview.after_count), (2, 1))
        self.assertIn("label = f'{imp.cache_from_source(path)=}'", preview.updated_source)
        self.assertIn("from configparser import ConfigParser as SafeConfigParser", preview.updated_source)
        self.assertEqual(decisions[(IMP_RULE, 1, 1)], "debugFStringLabelChanged")

    def test_split_keeps_inline_suite_and_nested_indentation(self):
        cases = (
            ("if ready: from imp import reload, source_from_cache  # end",
             "if ready: from importlib import reload; from importlib.util import source_from_cache  # end"),
            ("def f():\n    from imp import reload, " + chr(92) + "\n        cache_from_source\n    return reload",
             "def f():\n    from importlib import reload\n    from importlib.util import cache_from_source"
             "\n    return reload"),
            ("from imp import (reload, cache_from_source)\n",
             "from importlib import (reload,)\nfrom importlib.util import (cache_from_source)\n"),
        )
        for source, expected in cases:
            with self.subTest(source=source):
                preview = preview_patch(source, first_imp(source), "3.12", "demo.py")
                self.assertEqual(preview.updated_source, expected)

    def test_zip_preview_uses_member_path_and_keeps_other_warning_visible(self):
        zipped = BytesIO()
        source = "from imp import reload\nfrom imp import find_module\nreload(mod)\n"
        with ZipFile(zipped, "w") as archive:
            archive.writestr("src/some file.py", source)
        sources = {}
        report = scan_uploads([("demo.zip", zipped.getvalue())], "3.12", sources=sources)
        row, = report["files"]
        first, second = row["findings"]
        self.assertEqual(sources[row["path"]], source)
        preview = preview_patch(sources[row["path"]], first, "3.12", row["path"])
        self.assertEqual((preview.before_count, preview.after_count), (2, 1))
        self.assertIn("--- a/src/some file.py\t", preview.diff)
        self.assertIn(" from imp import find_module", preview.diff)
        self.assertIsNone(preview_patch(source, second, "3.12", row["path"]))

    def test_questions_only_use_recognized_public_api_names(self):
        source = "import imp as private\nprivate.find_module('private.path')\nprivate._secret()\n"
        self.assertEqual(imp_question_operations(source, first_imp(source)), ("find_module",))

    def test_file_preview_combines_edits_with_original_offsets_and_keeps_manual_change(self):
        source = ("from imp import reload; from imp import cache_from_source\n"
                  "from configparser import SafeConfigParser as Config\n"
                  "from imp import find_module\n")
        preview = preview_file_patch(source, "3.12", "demo.py")
        self.assertEqual((preview.before_count, preview.after_count), (4, 1))
        self.assertIn("+from importlib import reload; from importlib.util import cache_from_source", preview.diff)
        self.assertIn("+from configparser import ConfigParser as Config", preview.diff)
        self.assertIn(" from imp import find_module", preview.diff)

    def test_editor_shows_patch_and_verified_upgrade_without_sending_local_code(self):
        from streamlit.testing.v1 import AppTest

        from tests.fixtures import QueueClient, chunk, draft, verification, verdict

        app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=20).run()
        app.sidebar.radio[0].set_value("Kiểm tra tương thích").run()
        app.selectbox[0].set_value("3.12").run()
        source = "import imp as private_alias\nprivate_alias.reload(private_module)\n"
        app.text_area[0].input(source).run()
        old, new = chunk("imp311", "3.11"), chunk("imp312", "3.12")
        payload = {"status": "answer", "claims": draft("imp311", "3.11")["claims"] + draft("imp312", "3.12")["claims"]}
        payload["claims"][1]["text"] = "Dùng importlib.reload để nạp lại mô-đun."
        client = QueueClient([payload, verification(verdict(eid="imp311"), verdict("c2", eid="imp312"))])
        comparison = {"symbol": "imp", "sources": {"3.11": old, "3.12": new}, "references": [],
                      "summary": "Đã gỡ trong 3.12.", "suggestion": "Dùng importlib.", "snapshots": {"3.11": "a", "3.12": "b"}}
        next(item for item in app.checkbox if item.label == "Xem trước bản vá").check().run()
        self.assertTrue(any("+import importlib as private_alias" in item.value for item in app.code))
        self.assertTrue(any("giảm từ 1 xuống 0" in item.value for item in app.caption))
        self.assertEqual(len(app.get("download_button")), 2)
        with (patch("src.ui.compatibility_ui.compare_api_312", return_value=comparison),
              patch("src.ui.compatibility_ui.GeminiClient", return_value=client)):
            next(item for item in app.button if item.label == "Đối chiếu để nâng cấp").click().run()
            self.assertEqual(client.calls, [])
            next(item for item in app.button if item.label == "Hỏi Gemini cách nâng cấp").click().run()
            self.assertFalse(app.exception)
            self.assertFalse(app.error)
            self.assertEqual(app.text_area[0].value, source)
            self.assertIn(payload["claims"][1]["text"], [item.value for item in app.text])
            for call in client.calls:
                question = call["payload"]["question"]
                self.assertIn("imp.reload", question)
                self.assertNotIn("private_alias", str(call["payload"]))
                self.assertNotIn("private_module", str(call["payload"]))
        combined = "from imp import reload\nfrom configparser import SafeConfigParser\n"
        app.text_area[0].input(combined).run()
        next(item for item in app.checkbox if item.label == "Xem trước bản vá cả tệp").check().run()
        self.assertTrue(any("giảm từ 2 xuống 0" in item.value for item in app.caption))
        self.assertTrue(any("+from importlib import reload" in item.value
                            and "+from configparser import ConfigParser as SafeConfigParser" in item.value
                            for item in app.code))
        self.assertEqual(app.text_area[0].value, combined)
