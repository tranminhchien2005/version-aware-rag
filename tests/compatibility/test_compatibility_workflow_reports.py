import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from scripts.audit.annotate_compatibility import annotations
from scripts.audit.check_compatibility import scan_paths
from scripts.audit.compare_compatibility_snapshots import compare_history
from scripts.audit.describe_compatibility_changes import describe_changes
from scripts.audit.summarize_compatibility import render_summary
from src.compatibility.compatibility_exports import build_snapshot


class CompatibilityWorkflowReportTests(unittest.TestCase):
    def test_annotations_group_new_findings_and_escape_runner_commands(self):
        result = {"baselineState": "new", "ruleId": "PY-RULE", "message": {"text": "Value 25%\r\n::error::data"},
                  "locations": [{"physicalLocation": {"artifactLocation": {"uri": "pkg/a%2Cb%3Ac.py"},
                                                     "region": {"startLine": 3, "startColumn": 2}}}]}
        unchanged = dict(result, baselineState="unchanged", ruleId="PY-OLD")
        bad_path = dict(result, locations=[{"physicalLocation": {"artifactLocation": {"uri": "../other.py"},
                                                               "region": {"startLine": 1}}}])
        report = {"runs": [{"automationDetails": {"id": f"python-compatibility/{version}/"},
                            "results": [result, unchanged, bad_path]} for version in ("3.10", "3.11")]}
        self.assertEqual(list(annotations(report)), [
            "::warning file=pkg/a%2Cb%3Ac.py,line=3,col=2,title=PY-RULE · Python 3.10%2C 3.11::Value 25%25%0D%0A::error::data"
        ])

    @unittest.skipUnless(shutil.which("git"), "Git is required to check changed files")
    def test_describes_changes_and_uses_the_same_python_scope_for_both_revisions(self):
        with TemporaryDirectory() as directory:
            repo = Path(directory)

            def git(*args):
                return subprocess.check_output(["git", "-C", str(repo), *args], stderr=subprocess.PIPE).decode().strip()

            git("init", "-q")
            git("config", "user.name", "Test")
            git("config", "user.email", "test@example.invalid")
            initial = {"move.py": "move = 1\n", "out.py": "out = 2\n", "source.txt": "value = 42\n",
                       "delete.py": "missing = 7\n", "edit.py": "edit = True\n", "notes.txt": "text\n"}
            for name, source in initial.items():
                (repo / name).write_text(source, encoding="utf-8")
            git("add", ".")
            git("commit", "-qm", "base")
            base = git("rev-parse", "HEAD")
            for old, new in (("move.py", "moved file.PY"), ("out.py", "out.txt"), ("source.txt", "source.py")):
                (repo / old).rename(repo / new)
            (repo / "delete.py").unlink()
            (repo / "edit.py").write_text("edit = False\n", encoding="utf-8")
            (repo / "added.py").write_text("added = None\n", encoding="utf-8")
            (repo / "notes.txt").write_text("updated text\n", encoding="utf-8")
            git("add", "-A")
            git("commit", "-qm", "head")

            changes = describe_changes(repo, base)
            self.assertEqual((changes["base_sha"], changes["head_sha"]), (base, git("rev-parse", "HEAD")))
            self.assertEqual(changes["scope"], ["added.py", "delete.py", "edit.py", "move.py", "moved file.PY",
                                                "out.py", "source.py"])
            self.assertCountEqual([(row["status"], row["before_path"], row["after_path"],
                                    row["scan_before"], row["scan_after"]) for row in changes["files"]],
                                  [("added", None, "added.py", False, True),
                                   ("deleted", "delete.py", None, True, False),
                                   ("modified", "edit.py", "edit.py", True, True),
                                   ("renamed", "move.py", "moved file.PY", True, True),
                                   ("renamed", "out.py", "out.txt", True, False),
                                   ("renamed", "source.txt", "source.py", False, True)])
            summary = render_summary({"runs": []}, "scan", changed_files=changes)
            self.assertIn("compatibility-changes.json", summary)
            self.assertIn("**3** đổi tên", summary)

    def test_history_reports_net_and_replaced_findings_even_after_a_compiler_patch_update(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "script.py"

            def snapshot(content):
                source.write_text(content, encoding="utf-8")
                return build_snapshot(scan_paths([root], "all"), root, [root])

            previous = snapshot("import tomllib\nimport asyncore\n")
            current = snapshot("\nimport tomllib\nimport tomllib\nfrom imp import reload\n")
            previous["syntax_parsers"] = {"3.12": "3.12.10"}
            current["syntax_parsers"] = {"3.12": "3.12.11"}

        report = compare_history(current, previous, baseline_run=123)
        self.assertEqual(report["status"], "compared")
        self.assertEqual([(row["target_version"], row["delta"], row["introduced"], row["resolved"])
                          for row in report["targets"]], [("3.10", 1, 1, 0), ("3.11", 0, 0, 0), ("3.12", 0, 1, 1)])
        self.assertEqual({row["rule_id"]: row["delta"] for row in report["rules"]},
                         {"PY-TOMLLIB": 1, "PY-ASYNCORE-REMOVED": -1, "PY-IMP-REMOVED": 1})
        summary = render_summary({"runs": []}, "scan", history=report)
        self.assertIn("| 3.12 | 1 | 1 | +0 | 1 | 1 |", summary)
        self.assertIn("| 3.12 | PY-ASYNCORE-REMOVED | 1 | 0 | -1 | 0 | 1 |", summary)
        self.assertIn("3.12.10 → 3.12.11", summary)
        self.assertIn("compatibility-history.json", summary)

    def test_history_distinguishes_first_scan_from_unavailable_or_incompatible_baselines(self):
        current = {"scope": ["."], "targets": ["3.12"], "findings": [], "syntax_parsers": {"3.12": "3.12.11"}}
        self.assertEqual(compare_history(current)["status"], "initial")
        self.assertEqual(compare_history(current, baseline_unavailable=True)["status"], "baseline_unavailable")
        self.assertEqual(compare_history(current, dict(current, scope=["src"]))["status"], "incompatible")
        self.assertEqual(compare_history(current, dict(current, syntax_parsers={}))["status"], "incompatible")
