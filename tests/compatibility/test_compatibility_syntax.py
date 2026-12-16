import ast
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

from scripts.audit.check_compatibility import main
from src.compatibility.scanner import scan_compatibility_targets, scan_rglob
from src.compatibility.compatibility_rules import SYNTAX_RULES, TARGETS


class CompatibilitySyntaxTests(unittest.TestCase):
    def test_python_311_syntax_is_reported_only_for_older_target(self):
        examples = {
            "PY-SYNTAX-EXCEPT-STAR": ("try:\n    pass\nexcept * ValueError:\n    pass\n", "except *", 3),
            "PY-SYNTAX-SUBSCRIPT-UNPACK": ("value = data[(0), *indices, (2)]\n", "*indices", 1),
            "PY-SYNTAX-VARARG-UNPACK": ("def collect(*items: *Ts):\n    pass\n", "*Ts", 1),
        }
        for rule in (rule for rule in SYNTAX_RULES if rule.minimum_version == "3.11"):
            source, expression, line = examples[rule.rule_id]
            with self.subTest(rule=rule.rule_id):
                results = scan_compatibility_targets(source, TARGETS)
                finding, = results["3.10"]
                self.assertEqual((finding.rule_id, finding.category, finding.minimum_version),
                                 (rule.rule_id, "syntax", "3.11"))
                self.assertEqual((finding.line, finding.expression, finding.documentation_url),
                                 (line, expression, rule.documentation_url))
                self.assertEqual(results["3.11"], [])
                self.assertEqual(results["3.12"], [])

    def test_earlier_syntax_and_text_with_similar_spelling_do_not_match(self):
        source = (
            "message = 'except* Error, data[*lookalike], for a in *items'\n"
            "# def collect(*items: *Ts): ...\n"
            "data[(*indices,)]\n"
            "data[((*indices,))]\n"
            "data[(x, *indices), y]\n"
            "data[(*indices,), :]\n"
            "for value in (*items, *other):\n    pass\n"
            "for value in *items, *other:\n    pass\n"
            "for *head, last in [(1, 2)]:\n    pass\n"
            "try:\n    pass\nexcept ValueError:\n    pass\n"
            "def collect(*items: tuple[int, ...]):\n    call(*items)\n"
        )
        self.assertEqual(scan_compatibility_targets(source, TARGETS), dict.fromkeys(TARGETS, []))

    def test_syntax_is_checked_even_in_unreachable_branches_without_scanning_their_apis(self):
        source = (
            "import sys\n"
            "import math\n"
            "if sys.version_info >= (3, 11):\n"
            "    math.cbrt(8)\n"
            "    data[*indices]\n"
            "    try:\n"
            "        pass\n"
            "    except* ValueError:\n"
            "        pass\n"
            "    except* TypeError:\n"
            "        pass\n"
        )
        rows = scan_compatibility_targets(source, TARGETS)
        self.assertEqual([(finding.line, finding.rule_id) for finding in rows["3.10"]],
                         [(5, "PY-SYNTAX-SUBSCRIPT-UNPACK"), (8, "PY-SYNTAX-EXCEPT-STAR"),
                          (10, "PY-SYNTAX-EXCEPT-STAR")])
        self.assertFalse(rows["3.11"] or rows["3.12"])
        self.assertEqual(scan_rglob(source, "3.10"), [])

    def test_exact_positions_with_unicode_and_continued_except_header(self):
        source = ("label = 'dấu\u2028phẩy'; data[*indices]\r\n"
                  "try:\r\n    pass\r\nexcept \\\r\n    * (ValueError,):\r\n    pass\r\n")
        rows = scan_compatibility_targets(source, ["3.10"])["3.10"]
        index, handler = rows
        self.assertEqual((index.line, index.column, index.end_column),
                         (1, source.index("*indices") + 1, source.index("*indices") + len("*indices") + 1))
        self.assertEqual((handler.line, handler.column, handler.end_line, handler.end_column), (4, 1, 5, 6))
        self.assertEqual(handler.expression.replace("\r\n", "\n"), "except \\\n    *")

    def test_async_for_unpack_in_expression_is_accepted_in_python_310(self):
        source = "async def run():\n    async for value in *left, right:\n        pass\n"
        rows = scan_compatibility_targets(source, TARGETS)
        self.assertEqual(rows, dict.fromkeys(TARGETS, []))

    def test_type_alias_and_generic_declarations_when_the_parser_supports_them(self):
        source = ("type Pair[T] = tuple[T, T]\n"
                  "class Box[T]:\n    pass\n"
                  "def pair[T, U](a: T, b: U):\n    return a, b\n"
                  "async def wrap[T](value: T):\n    return value\n")
        if not hasattr(ast, "TypeAlias"):
            with self.assertRaises(SyntaxError):
                scan_compatibility_targets(source, TARGETS)
            return
        rows = scan_compatibility_targets(source, TARGETS)
        for target in ("3.10", "3.11"):
            self.assertEqual([(finding.rule_id, finding.expression) for finding in rows[target]], [
                ("PY-SYNTAX-TYPE-ALIAS", "type Pair"),
                ("PY-SYNTAX-TYPE-PARAMETERS", "T"),
                ("PY-SYNTAX-TYPE-PARAMETERS", "T, U"),
                ("PY-SYNTAX-TYPE-PARAMETERS", "T"),
            ])
        self.assertEqual(rows["3.12"], [])

    def test_zip_cli_distinguishes_target_findings_from_files_the_parser_cannot_read(self):
        with tempfile.TemporaryDirectory() as temporary:
            archive = Path(temporary) / "project.zip"
            with ZipFile(archive, "w") as zipped:
                zipped.writestr("pkg/target.py", "import tomllib\nok = data[*indices]\n")
                zipped.writestr("pkg/broken.py", "if:\n")
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                self.assertEqual(main([str(archive), "--target", "all", "--format", "json"]), 2)
            report = json.loads(output.getvalue())
            self.assertEqual(report["files_scanned"], 1)
            self.assertEqual(len(report["errors"]), 1)
            self.assertTrue(report["errors"][0]["path"].endswith("pkg/broken.py"))
            by_version = {row["target_version"]: row["files"][0]["findings"] for row in report["targets"]}
            self.assertEqual([finding["category"] for finding in by_version["3.10"]], ["api", "syntax"])
            self.assertEqual(by_version["3.11"], [])
            self.assertEqual(by_version["3.12"], [])
