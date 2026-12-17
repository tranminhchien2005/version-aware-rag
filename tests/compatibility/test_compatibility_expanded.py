"""Check actual version boundaries, scope resolution, reporting and CLI failures."""
import contextlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from scripts.audit.check_compatibility import main, scan_paths
from src.core.common import ROOT
from src.compatibility.scanner import scan_compatibility, scan_compatibility_targets, scan_rglob
from src.compatibility.compatibility_rules import API_RULES, RULES, TARGETS


class ExpandedCompatibilityTests(unittest.TestCase):
    def test_import_fallback_selects_the_replacement_and_always_checks_finally(self):
        source = ("import inspect\ntry:\n    import tomllib as parser\n"
                  "except ModuleNotFoundError:\n    import math as parser\n"
                  "else:\n    inspect.getargspec(f)\n"
                  "finally:\n    inspect.formatargspec()\nparser.cbrt(8)")
        result = scan_compatibility_targets(source, ["3.10", "3.11", "3.12"])
        self.assertEqual([f.symbol for f in result["3.10"]], ["math.cbrt"])
        for target in ("3.11", "3.12"):
            self.assertEqual([f.symbol for f in result[target]], ["inspect.getargspec", "inspect.formatargspec"])

    def test_import_fallback_checks_wrong_exception_shadowing_and_broken_replacement(self):
        primary = "try:\n    from inspect import getargspec as args\n"
        valid = "    from inspect import signature as args"
        self.assertFalse(scan_compatibility(primary + "except ImportError:\n" + valid, "3.12"))
        for source in (primary + "except ModuleNotFoundError:\n" + valid,
                       primary + "except ImportError:\n    raise",
                       primary + "except ImportError:\n    from inspect import signature as other",
                       "ImportError = CustomError\n" + primary + "except ImportError:\n" + valid):
            self.assertIn("inspect.getargspec", [f.symbol for f in scan_compatibility(source, "3.12")])
        broken = primary + "except ImportError:\n    from inspect import formatargspec as args"
        self.assertEqual([f.symbol for f in scan_compatibility(broken, "3.12")], ["inspect.formatargspec"])

    def test_missing_module_when_importing_a_member(self):
        source = ("try:\n    from tomllib import loads\nexcept ModuleNotFoundError:\n"
                  "    from tomli import loads\nelse:\n    import inspect\n    inspect.getargspec(f)")
        self.assertFalse(scan_compatibility(source, "3.10"))
        self.assertEqual([f.symbol for f in scan_compatibility(source, "3.11")], ["inspect.getargspec"])

    def test_hasattr_known_unknown_and_shadowed_predicates(self):
        source = ("import inspect as i\nfrom builtins import hasattr as has\n"
                  "if has(i, 'getargspec'):\n    i.getargspec(f)\n"
                  "else:\n    i.formatargspec()\n"
                  "def custom(hasattr):\n    if hasattr(i, 'getargspec'):\n        i.getargspec(f)\n"
                  "if hasattr(i, name):\n    i.getargspec(f)\n")
        self.assertEqual([f.line for f in scan_compatibility(source, "3.12")], [6, 9, 11])
        self.assertEqual(scan_compatibility("import math\nif hasattr(math, 'cbrt') and math.cbrt(8): pass", "3.10"), [])

    def test_indexed_major_minor_with_aliases_and_chained_bounds(self):
        source = ("from sys import version_info as v\nfrom pathlib import Path\nminor = v[1]\n"
                  "if 3 == v[0] and 10 <= minor < 12:\n    Path().glob('*', case_sensitive=True)\n"
                  "else:\n    import asyncore\n")
        for target, line in (("3.10", 5), ("3.11", 5), ("3.12", 7)):
            with self.subTest(target=target):
                self.assertEqual([f.line for f in scan_compatibility(source, target)], [line])

    def test_unresolved_version_indices_keep_both_paths(self):
        for setup, expression in (("import sys as s", "s.version_info[2]"),
                                  ("import sys as s", "s.version_info[i]"),
                                  ("import sys as s\ns = other", "s.version_info[1]")):
            with self.subTest(expression=expression):
                source = f"{setup}\nif {expression} < 12:\n    import asyncore\nelse:\n    import asynchat"
                self.assertEqual([f.symbol for f in scan_compatibility(source, "3.12")], ["asyncore", "asynchat"])

    def test_chained_version_range_at_each_target(self):
        source = ("from sys import version_info as v\nfrom pathlib import Path\n"
                  "if (3, 10) <= v < (3, 12):\n    Path().glob('*', case_sensitive=True)\n"
                  "else:\n    import asyncore\n")
        for target, line in (("3.10", 4), ("3.11", 4), ("3.12", 6)):
            with self.subTest(target=target):
                self.assertEqual([f.line for f in scan_compatibility(source, target)], [line])

    def test_unknown_link_and_short_circuit_in_longer_chains(self):
        source = ("import sys, inspect\n"
                  "x = bound < sys.version_info < (3, 12) < inspect.getargspec\n"
                  "if bound < sys.version_info.minor <= 12:\n    import asyncore\n"
                  "else:\n    import asynchat\n"
                  "if 12 <= sys.version_info.minor < 13 and flag:\n    inspect.formatargspec\n")
        self.assertEqual([f.line for f in scan_compatibility(source, "3.12")], [4, 6, 8])

    def test_compound_guards_with_unknown_operands(self):
        for guard, lines in (
                ("sys.version_info < (3, 12) and debug", [5]),
                ("debug and sys.version_info < (3, 12)", [5]),
                ("debug or sys.version_info >= (3, 12)", [3]),
                ("not (debug and (flag or sys.version_info < (3, 12)))", [3, 5])):
            with self.subTest(guard=guard):
                source = f"import sys\nif {guard}:\n    import asyncore\nelse:\n    import asynchat"
                self.assertEqual([f.line for f in scan_compatibility(source, "3.12")], lines)

    def test_only_reachable_operands_are_scanned_in_evaluation_order(self):
        source = ("import sys, inspect\n"
                  "x = sys.version_info >= (3, 12) or inspect.getargspec\n"
                  "if sys.version_info < (3, 12) and inspect.getargspec:\n    pass\n"
                  "x = inspect.formatargspec and sys.version_info < (3, 12) and inspect.getargspec\n")
        findings = scan_compatibility(source, "3.12")
        self.assertEqual([(f.line, f.symbol) for f in findings], [(5, "inspect.formatargspec")])

    def test_optional_walrus_binding_is_known_only_on_the_reachable_path(self):
        source = ("import inspect\n"
                  "if debug and (api := inspect):\n    api.getargspec(f)\n"
                  "else:\n    api.getargspec(f)\napi.getargspec(f)\n")
        self.assertEqual([f.line for f in scan_compatibility(source, "3.12")], [3])

    def test_version_guard_selects_imports_and_keeps_branch_bindings(self):
        source = ("import sys as system\n"
                  "if system.version_info < (3, 12):\n    import asyncore\n"
                  "elif (3, 12) <= system.version_info:\n    import inspect as selected\n"
                  "else:\n    import asynchat\nselected.getargspec(func)\n")
        self.assertEqual([f.symbol for f in scan_compatibility(source, "3.12")], ["inspect.getargspec"])
        self.assertEqual(scan_compatibility(source, "3.11"), [])

    def test_version_tuple_length_and_alias_in_conditional_expression(self):
        source = ("from sys import version_info as v\nimport inspect\n"
                  "a = inspect.getargspec if v == (3, 11) else None\n"
                  "b = inspect.getargspec if v[:2] == (3, 11) else None\n"
                  "c = inspect.getargspec if not (v.minor >= 12) else None\n")
        self.assertEqual([f.line for f in scan_compatibility(source, "3.11")], [4, 5])
        self.assertEqual(scan_compatibility(source, "3.12"), [])

    def test_unknown_patch_level_or_shadowed_sys_keeps_both_branches(self):
        source = ("import sys\nif sys.version_info < (3, 12, 4):\n    import asyncore\n"
                  "else:\n    import asynchat\n"
                  "def check(sys):\n    if sys.version_info < (3, 11):\n        import asyncore\n")
        self.assertEqual([f.line for f in scan_compatibility(source, "3.12")], [3, 5, 8])

    def test_sumprod_and_path_walk_guards(self):
        source = ("import math as m\nfrom pathlib import Path\np = Path('.')\n"
                  "if hasattr(p, 'walk'): p.walk()\nif hasattr(m, 'sumprod'): m.sumprod(a, b)\n"
                  "m.sumprod(a, b)\np.walk()")
        self.assertEqual([(f.symbol, f.line) for f in scan_compatibility(source, "3.11")],
                         [("math.sumprod", 6), ("pathlib.Path.walk", 7)])
        self.assertFalse(scan_compatibility(source, "3.12"))

    def test_every_rule_on_both_sides_of_its_version_boundary(self):
        typed_arguments = {set: "{1, 2}", tuple: "(1, 2)", float: "10.0"}
        for rule in API_RULES:
            if rule.symbol.startswith("pathlib.Path."):
                method = rule.symbol.rsplit(".", 1)[1]
                args = f"'*', {rule.keyword}=False" if rule.keyword else ""
                source = f"from pathlib import Path\nPath('.').{method}({args})"
            else:
                module = rule.symbol.rpartition(".")[0] or rule.symbol
                source = f"import {module}"
                if module != rule.symbol:
                    source += f"\n{rule.symbol}"
                    if rule.keyword:
                        source += f"(items, {rule.keyword}=callback)"
                    elif rule.rejected_types:
                        value = typed_arguments[rule.rejected_types[0]]
                        source += f"({value}, 1)" if rule.symbol == "random.sample" else f"({value})"
            if rule.removed_in:
                affected = TARGETS[TARGETS.index(rule.removed_in):]
            else:
                affected = TARGETS[:TARGETS.index(rule.minimum_version)]
            for target, findings in scan_compatibility_targets(source, TARGETS).items():
                with self.subTest(rule=rule.rule_id, target=target):
                    if target in affected:
                        self.assertEqual([f.rule_id for f in findings], [rule.rule_id])
                        self.assertEqual(findings[0].documentation_url, rule.documentation_url)
                    else:
                        self.assertFalse(findings)

    def test_removed_shuffle_argument_matches_calls_through_aliases(self):
        source = ("import random as rng\nfrom random import shuffle as mix, Random\n"
                  "mix(items, callback)\nrng.shuffle(items, random=callback)\n"
                  "generator = Random(7)\nbound = generator.shuffle\nbound(items, callback)\n"
                  "rng.SystemRandom().shuffle(items, *parts, random=callback)\n"
                  "unbound = Random.shuffle\nunbound(generator, items, callback)\n"
                  "mix(items)\nbound(items)\nunbound(generator, items)\n"
                  "mix(items, *parts, **options)\n"
                  "def use_custom(mix):\n    mix(items, callback)\n"
                  "mix = custom.shuffle\nmix(items, callback)\n")
        self.assertFalse(scan_compatibility(source, "3.10"))
        for target in ("3.11", "3.12"):
            with self.subTest(target=target):
                findings = scan_compatibility(source, target)
                self.assertEqual([f.line for f in findings], [3, 4, 7, 8, 10])
                self.assertTrue(all(f.symbol == "random.shuffle" and f.removed_in == "3.11" for f in findings))
                self.assertIn("Tham số random", findings[0].message)
                self.assertEqual(findings[0].expression, "mix(items, callback)")

    def test_removed_api_guards_and_fallback_work_in_the_example(self):
        source = (ROOT / "examples/compatibility/removed_apis.py").read_text(encoding="utf-8")
        findings = scan_compatibility_targets(source, TARGETS)
        self.assertEqual({v: [f.symbol for f in rows] for v, rows in findings.items()}, {
            "3.10": [],
            "3.11": ["random.shuffle", "random.seed", "random.sample"],
            "3.12": ["pkgutil.ImpImporter", "random.shuffle", "random.seed", "random.sample", "random.randrange"],
        })
        guard = ("import pkgutil as utils\nif hasattr(utils, 'ImpLoader'):\n"
                 "    loader = utils.ImpLoader\nelse:\n    from . import ImpLoader\n"
                 "if enabled:\n    from imp import reload\n")
        self.assertEqual([f.symbol for f in scan_compatibility(guard, "3.12")], ["imp"])

    def test_sample_checks_population_through_aliases_and_known_set_types(self):
        source = ("import random as rng\nfrom random import sample as pick\n"
                  "values = {1, 2, 3}\npick(values, 2)\n"
                  "rng.Random().sample(population={x for x in items}, k=1)\n"
                  "draw = rng.SystemRandom().sample\ndraw(frozenset(items), 1)\n"
                  "unbound = rng.Random.sample\nunbound(rng.Random(), set(items), 1)\n"
                  "pick([1, 2], 1, counts={1, 2})\npick([1, 2], {1})\npick({1: 2}, 1)\n"
                  "def shadow(set):\n    pick(set(items), 1)\n"
                  "def local():\n    values = {3, 4}\n    pick(values, 1)\n"
                  "pick(*(values, 1))\n")
        self.assertFalse(scan_compatibility(source, "3.10"))
        for target in ("3.11", "3.12"):
            with self.subTest(target=target):
                findings = scan_compatibility(source, target)
                self.assertEqual([f.line for f in findings], [4, 5, 7, 9, 17])
                self.assertTrue(all(f.rule_id == "PY-RANDOM-SAMPLE-SET" for f in findings))

    def test_seed_warns_for_known_tuple_and_frozenset_but_system_seed_is_ignored(self):
        source = ("import random\nfrom builtins import tuple as make_tuple\n"
                  "random.seed((1, 2))\nrandom.Random().seed(a=make_tuple(items))\n"
                  "again = random.Random.seed\nagain(random.Random(), frozenset(items))\n"
                  "random.SystemRandom().seed((1, 2))\n"
                  "random.SystemRandom.seed(random.SystemRandom(), (1, 2))\n"
                  "random.seed('one:two')\nrandom.seed(a=1.0)\nrandom.seed(4, version=2)\n")
        self.assertFalse(scan_compatibility(source, "3.10"))
        for target in ("3.11", "3.12"):
            with self.subTest(target=target):
                findings = scan_compatibility(source, target)
                self.assertEqual([f.line for f in findings], [3, 4, 6])
                self.assertTrue(all(f.rule_id == "PY-RANDOM-SEED-TYPE" for f in findings))

    def test_randrange_checks_each_bound_and_step_in_evaluation_order(self):
        source = ("from random import randrange, Random\n"
                  "limit = 10.0\nrandrange(limit)\nrandrange(-2.0, 10)\n"
                  "Random().randrange(1, stop=10.0, step=1.0)\n"
                  "Random.randrange(Random(), 1, 10, 1.0)\n"
                  "randrange(1, 10, 2)\nrandrange((limit := 1), stop=limit)\n"
                  "randrange(1, (limit := 10.0))\nrandrange(float(10))\n")
        self.assertFalse(scan_compatibility(source, "3.10"))
        self.assertFalse(scan_compatibility(source, "3.11"))
        findings = scan_compatibility(source, "3.12")
        self.assertEqual([f.line for f in findings], [3, 4, 5, 6, 9, 10])
        self.assertTrue(all(f.rule_id == "PY-RANDOM-RANDRANGE-FLOAT" for f in findings))

    def test_typed_rules_respect_version_branches_and_uncertain_values(self):
        source = ("from random import sample, seed, randrange\nimport sys\n"
                  "if sys.version_info < (3, 11):\n    sample({1, 2}, 1)\n    seed((1, 2))\n"
                  "if sys.version_info < (3, 12):\n    randrange(10.0)\n"
                  "if flag:\n    population = {1, 2}\nelse:\n    population = [1, 2]\n"
                  "sample(population, 1)\n"
                  "population = {1, 2}\ndef later():\n    sample(population, 1)\n"
                  "population = [1, 2]\n")
        self.assertEqual(scan_compatibility_targets(source, TARGETS), {target: [] for target in TARGETS})

    def test_removed_module_and_aliases_across_targets(self):
        source = ("from asyncore import dispatcher\nimport inspect as i\ni.getargspec(f)\n"
                  "from inspect import formatargspec as fmt\ni = custom\ni.getargspec(f)\n"
                  "from .asyncore import dispatcher\n")
        for target, expected in (("3.10", []), ("3.11", [3, 4]), ("3.12", [1, 3, 4])):
            findings = scan_compatibility(source, target)
            self.assertEqual([f.line for f in findings], expected)
            self.assertTrue(all(f.to_dict()["removed_in"] in ("3.11", "3.12") for f in findings))

    def test_direct_imports_report_once_and_module_aliases_resolve(self):
        source = ("from math import cbrt as cube, exp2\n"
                  "cube(8); exp2(2)\n"
                  "import asyncio as aio\n"
                  "group = aio.TaskGroup\n"
                  "group()\n")
        findings = scan_compatibility(source, "3.10")
        self.assertEqual([(f.symbol, f.line) for f in findings],
                         [("math.cbrt", 1), ("math.exp2", 1), ("asyncio.TaskGroup", 4)])
        self.assertEqual(scan_compatibility(source, "3.11"), [])

    def test_tomllib_import_forms_are_not_duplicated(self):
        for source in ("import tomllib as toml\ntoml.loads('')",
                       "from tomllib import loads, load\nloads('')",
                       "import tomllib, tomllib as toml",
                       "from tomllib import *"):
            with self.subTest(source=source):
                self.assertEqual([f.symbol for f in scan_compatibility(source, "3.10")], ["tomllib"])
        self.assertEqual(scan_compatibility("from .tomllib import loads", "3.10"), [])

    def test_path_aliases_assignment_and_path_join(self):
        source = ("import pathlib as pl\nfrom pathlib import Path as P\n"
                  "root: P = P('.')\nother = root / 'data'\n"
                  "other.glob('*', case_sensitive=False)\n"
                  "pl.Path('.').rglob('*', case_sensitive=True)\n")
        self.assertEqual([f.line for f in scan_compatibility(source, "3.11")], [5, 6])
        self.assertEqual([line for line, _ in scan_rglob(source, "3.11")], [6])

    def test_supported_calls_and_unrelated_names_do_not_report(self):
        source = ("import math\nfrom pathlib import Path\n"
                  "math.sqrt(4)\nPath('.').glob('*')\nPath.rglob\n"
                  "class Custom:\n    def glob(self, **kw): pass\n"
                  "Custom().glob(case_sensitive=True)\n"
                  "math = Custom()\nmath.cbrt(8)\n"
                  "from . import asyncio\nasyncio.TaskGroup()\n")
        self.assertEqual(scan_compatibility(source, "3.10"), [])

    def test_parameters_and_local_assignment_shadow_outer_imports(self):
        source = ("import math\n"
                  "def one(math):\n    return math.cbrt(8)\n"
                  "def two():\n    math.cbrt(8)\n    math = object()\n"
                  "math.cbrt(8)\n")
        self.assertEqual([f.line for f in scan_compatibility(source, "3.10")], [7])

    def test_defaults_and_decorators_are_evaluated_in_outer_scope(self):
        source = ("import math\n"
                  "@math.cbrt\ndef one(math=math.exp2(2)):\n    return math.cbrt(8)\n"
                  "f = lambda math=math.cbrt(8): math.exp2(2)\n")
        self.assertEqual([(f.symbol, f.line) for f in scan_compatibility(source, "3.10")],
                         [("math.cbrt", 2), ("math.exp2", 3), ("math.cbrt", 5)])

    def test_class_attributes_do_not_leak_into_method_scope(self):
        source = ("import math\n"
                  "class Example:\n    math = object()\n    math.cbrt(8)\n"
                  "    def one(self):\n        return math.cbrt(8)\n"
                  "    two = lambda: math.exp2(2)\n")
        self.assertEqual([f.line for f in scan_compatibility(source, "3.10")], [6, 7])

    def test_for_with_except_and_augmented_assignment_shadow_bindings(self):
        for statement in ("for math in items:\n    math.cbrt(8)",
                          "with manager() as math:\n    math.cbrt(8)",
                          "try:\n    pass\nexcept Exception as math:\n    math.cbrt(8)",
                          "math += other\nmath.cbrt(8)"):
            with self.subTest(statement=statement):
                self.assertEqual(scan_compatibility("import math\n" + statement, "3.10"), [])

    def test_all_branches_scanned_but_uncertain_bindings_do_not_leak(self):
        source = ("if flag:\n    import math\n    math.cbrt(8)\n"
                  "else:\n    math = object()\nmath.cbrt(8)\n"
                  "try:\n    import tomllib\nexcept ImportError:\n    import tomli as tomllib\n")
        self.assertEqual([(f.symbol, f.line) for f in scan_compatibility(source, "3.10")],
                         [("math.cbrt", 3)])

    def test_unicode_columns_and_multiline_source_span(self):
        source = "import math\nlabel = 'Tiếng Việt'; math.cbrt(\n    8\n)\n"
        finding, = scan_compatibility(source, "3.10")
        self.assertEqual(finding.column, source.splitlines()[1].index("math") + 1)
        self.assertEqual(finding.expression, "math.cbrt")
        source = "from pathlib import Path\nPath('.').glob(\n    '*',\n    case_sensitive=False,\n)"
        finding, = scan_compatibility(source, "3.11")
        self.assertEqual((finding.line, finding.end_line, finding.end_column), (2, 5, 2))
        self.assertEqual(finding.expression, source.split("\n", 1)[1])

    def test_invalid_target_and_syntax_do_not_look_clean(self):
        with self.assertRaises(ValueError):
            scan_compatibility("pass", "3.9")
        with self.assertRaises(SyntaxError):
            scan_compatibility("if:", "3.12")

    def test_example_changes_with_target(self):
        source = (ROOT / "examples/compatibility/version_changes.py").read_text(encoding="utf-8")
        self.assertEqual(len(scan_compatibility(source, "3.10")), 7)
        self.assertEqual([f.symbol for f in scan_compatibility(source, "3.11")], ["pathlib.Path.glob"])
        self.assertEqual(scan_compatibility(source, "3.12"), [])

    def test_ui_shows_multiple_rules_and_updates_target(self):
        from streamlit.testing.v1 import AppTest

        app = AppTest.from_file(str(ROOT / "app.py")).run()
        app.sidebar.radio[0].set_value("Kiểm tra tương thích").run()
        app.text_area[0].input("import tomllib\nimport math\nmath.cbrt(8)").run()
        app.selectbox[0].set_value("3.10").run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.warning), 2)
        self.assertTrue(any("library/tomllib.html" in item.value for item in app.markdown))
        self.assertEqual(len(app.get("download_button")), 1)
        app.selectbox[0].set_value("3.11").run()
        self.assertFalse(app.warning)
        self.assertTrue(app.info)
        app.selectbox[0].set_value("So sánh 3 phiên bản").run()
        self.assertFalse(app.exception)
        self.assertEqual([str(metric.value) for metric in app.metric], ["2", "0", "0"])
        detail = next(radio for radio in app.radio if radio.label == "Xem chi tiết phiên bản")
        detail.set_value("3.12").run()
        self.assertFalse(app.exception)
        self.assertFalse(app.warning)
        self.assertEqual(len(app.get("download_button")), 1)
        app.selectbox[1].set_value("removed_apis.py").run()
        self.assertFalse(app.exception)
        self.assertEqual([str(metric.value) for metric in app.metric], ["0", "3", "5"])
        self.assertTrue(any("Tham số random" in warning.value for warning in app.warning))
        self.assertTrue(any("random.randrange()" in warning.value for warning in app.warning))

    def test_ui_shows_syntax_example_with_sources_and_target_boundary(self):
        from streamlit.testing.v1 import AppTest

        app = AppTest.from_file(str(ROOT / "app.py")).run()
        app.sidebar.radio[0].set_value("Kiểm tra tương thích").run()
        app.selectbox[1].set_value("syntax_versions.py").run()
        app.selectbox[0].set_value("So sánh 3 phiên bản").run()
        self.assertFalse(app.exception)
        self.assertEqual([str(metric.value) for metric in app.metric], ["3", "0", "0"])
        self.assertEqual(len(app.warning), 3)
        self.assertTrue(any("except*" in warning.value for warning in app.warning))
        self.assertTrue(any("peps.python.org/pep-0646/" in item.value for item in app.markdown))
        self.assertFalse(app.button)


class CompatibilityCliTests(unittest.TestCase):
    def test_matrix_json_preserves_individual_findings_and_reports_bad_files_once(self):
        path = self.folder / "good.py"
        path.write_text("import tomllib, asyncore", encoding="utf-8")
        for broken, status in ((False, 1), (True, 2)):
            if broken:
                (self.folder / "bad.py").write_text("if:", encoding="utf-8")
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                self.assertEqual(main([str(self.folder), "--target", "all", "--format", "json"]), status)
            report = json.loads(output.getvalue())
            self.assertEqual(report["files_scanned"], 1)
            self.assertEqual(len(report["errors"]), int(broken))
            self.assertEqual([r["finding_count"] for r in report["targets"]], [1, 0, 1])
            for row in report["targets"]:
                self.assertEqual(row["files"], scan_paths([path], row["target_version"])["files"])

    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name)

    def test_directory_deduplication_exclusions_and_no_execution(self):
        path = self.folder / "sample.py"
        path.write_text("raise RuntimeError('MUST_NOT_RUN')\nimport tomllib", encoding="utf-8")
        for name in (".venv", ".git", "node_modules"):
            ignored = self.folder / name / "ignored.py"
            ignored.parent.mkdir()
            ignored.write_text("if:", encoding="utf-8")
        report = scan_paths([self.folder, path, self.folder], "3.10")
        self.assertEqual(report["files_scanned"], 1)
        self.assertEqual(report["finding_count"], 1)
        self.assertEqual(report["errors"], [])

    def test_syntax_encoding_and_missing_path_errors_keep_good_results(self):
        (self.folder / "good.py").write_bytes(b"# coding: latin-1\nlabel = '\xe9'\nimport tomllib\n")
        (self.folder / "bad.py").write_text("if:", encoding="utf-8")
        (self.folder / "encoding.py").write_bytes(b"# coding: utf-8\n\xff")
        report = scan_paths([self.folder, self.folder / "missing.py"], "3.10")
        self.assertEqual(report["files_scanned"], 1)
        self.assertEqual(report["finding_count"], 1)
        self.assertEqual(len(report["errors"]), 3)
        self.assertEqual(next(e for e in report["errors"] if e["path"].endswith("bad.py"))["line"], 1)

    def test_cli_json_and_exit_codes(self):
        path = self.folder / "sample.py"
        path.write_text("import tomllib", encoding="utf-8")
        for target, expected in (("3.10", 1), ("3.11", 0)):
            with self.subTest(target=target):
                result = subprocess.run([sys.executable, "-m", "scripts.audit.check_compatibility", str(path),
                                         "--target", target, "--format", "json"], cwd=ROOT,
                                        capture_output=True, encoding="utf-8", timeout=15)
                self.assertEqual(result.returncode, expected, result.stderr)
                report = json.loads(result.stdout)
                self.assertEqual(report["finding_count"], expected)
                self.assertEqual(report["rule_count"], len(RULES))
        path.write_text("if:", encoding="utf-8")
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            self.assertEqual(main([str(path), "--target", "3.11", "--format", "json"]), 2)
        self.assertEqual(len(json.loads(output.getvalue())["errors"]), 1)

    def test_non_python_file_reports_error(self):
        path = self.folder / "notes.txt"
        path.write_text("import tomllib", encoding="utf-8")
        report = scan_paths([path], "3.10")
        self.assertEqual(report["files_scanned"], 0)
        self.assertEqual(len(report["errors"]), 1)
