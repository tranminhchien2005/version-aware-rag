"""Exercise the actual Actions shell steps in temporary Git repositories."""
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest

from src.core.common import ROOT


def _bash():
    if os.name == "nt":
        git = shutil.which("git")
        if git:
            bash = Path(git).resolve().parent.parent / "bin" / "bash.exe"
            if bash.is_file():
                return str(bash)
        return None
    return shutil.which("bash")


_BASH = _bash()
_INTERPRETERS = {key: os.environ.get(key) for key in ("PYTHON_310", "PYTHON_311", "PYTHON_312")}
_GH_FIXTURE = r'''#!/usr/bin/env bash
set -e
printf '%s\n' "$*" >> "$WORKFLOW_FIXTURE_LOG"
case "$1 $2" in
  'run list')
    printf '20\t920\n19\t919\n18\t918\n17\t917\n'
    ;;
  'api repos/fixture/project/actions/runs/919/artifacts?name=python-compatibility-snapshot')
    printf 'false\n'
    ;;
  'api repos/fixture/project/actions/runs/918/artifacts?name=python-compatibility-snapshot')
    printf 'true\n'
    ;;
  'api repos/fixture/project/actions/runs/917/artifacts?name=python-compatibility-snapshot')
    if [[ "$WORKFLOW_FIXTURE_MODE" == baseline ]]; then printf 'true\n'; else printf 'false\n'; fi
    ;;
  'run download')
    case "$3" in
      918) source=$WORKFLOW_FIXTURE_PREVIOUS ;;
      917) source=$WORKFLOW_FIXTURE_OLDER ;;
      *) exit 2 ;;
    esac
    if [[ "$WORKFLOW_FIXTURE_MODE" == download_failure ]]; then exit 1; fi
    while [[ "$1" != --dir ]]; do shift; done
    mkdir -p "$2"
    cp "$source" "$2/compatibility-snapshot.json"
    ;;
  *) exit 2 ;;
esac
'''


@unittest.skipUnless(_BASH and shutil.which("git") and importlib.util.find_spec("yaml") and all(_INTERPRETERS.values()),
                     "Requires Git, Bash, PyYAML and PYTHON_310, PYTHON_311, PYTHON_312")
class CompatibilityWorkflowTests(unittest.TestCase):
    def setUp(self):
        import yaml

        temporary = TemporaryDirectory(prefix="compatibility-workflow-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.repo = self.root / "repo"
        self.repo.mkdir()
        helpers = self.root / "bin"
        helpers.mkdir()
        gh = helpers / "gh"
        gh.write_text(_GH_FIXTURE, encoding="utf-8", newline="\n")
        gh.chmod(0o755)
        workflow = yaml.safe_load((ROOT / ".github/workflows/compatibility.yml").read_text(encoding="utf-8"))
        self.steps = {step["name"]: step["run"] for step in workflow["jobs"]["scan"]["steps"] if "run" in step}
        self.env = dict(os.environ, PYTHONPATH=str(ROOT), PYTHONUTF8="1", GH_TOKEN="fixture",
                        GITHUB_SERVER_URL="https://github.com", GITHUB_REPOSITORY="fixture/project",
                        GITHUB_REF_NAME="main", GITHUB_RUN_NUMBER="20", GITHUB_RUN_ID="920", SCANNED_REPO="fixture/project",
                        WORKFLOW_FIXTURE_GH=gh.as_posix(), WORKFLOW_FIXTURE_MODE="baseline",
                        PATH=os.pathsep.join((str(helpers), str(Path(_INTERPRETERS["PYTHON_312"]).parent),
                                             os.environ["PATH"])))
        self.env.update({key: Path(path).as_posix() for key, path in _INTERPRETERS.items()})
        self.git("init", "-q")
        self.git("config", "user.name", "Workflow fixture")
        self.git("config", "user.email", "fixture@example.invalid")
        self.git("config", "core.autocrlf", "false")

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.repo, stderr=subprocess.PIPE, text=True).strip()

    def commit(self, message):
        self.git("add", "-A")
        self.git("commit", "-qm", message)
        return self.git("rev-parse", "HEAD")

    def runner(self, name, event):
        self.output = self.root / name
        self.output.mkdir()
        self.env.update(RUNNER_TEMP=self.output.as_posix(), GITHUB_EVENT_NAME=event,
                        GITHUB_OUTPUT=(self.output / "outputs").as_posix(),
                        GITHUB_STEP_SUMMARY=(self.output / "summary").as_posix(),
                        WORKFLOW_FIXTURE_LOG=(self.output / "gh.log").as_posix(),
                        SCANNED_SHA=self.git("rev-parse", "HEAD"))

    def step(self, name, expected=0):
        script = self.steps[name]
        if name == "Compare with the previous scheduled snapshot":
            script = '[[ "$(command -v gh)" -ef "$WORKFLOW_FIXTURE_GH" ]]\n' + script
        result = subprocess.run([_BASH, "--noprofile", "--norc", "-e", "-o", "pipefail", "-c", script],
                                cwd=self.repo, env=self.env, capture_output=True, text=True,
                                encoding="utf-8", errors="replace", timeout=120)
        self.assertEqual(result.returncode, expected, f"{name}\n{result.stdout}\n{result.stderr}")
        return result.stdout

    def read_json(self, name):
        return json.loads((self.output / name).read_text(encoding="utf-8"))

    def test_pull_request_rename_and_patch_use_the_manifest(self):
        (self.repo / "old module.py").write_bytes(b"distinct_marker = 1234\n")
        (self.repo / "gone.py").write_bytes(b"obsolete_value = 99\n")
        (self.repo / "unrelated.py").write_bytes(b"if:\n")
        self.env["BASE_SHA"] = self.commit("base")
        (self.repo / "old module.py").rename(self.repo / "new module.py")
        (self.repo / "gone.py").unlink()
        (self.repo / "added.py").write_bytes(b"from imp import reload\n")
        self.commit("changes")
        self.runner("pr", "pull_request")
        self.step("Describe Python changes")
        self.env["MERGE_BASE"] = (self.output / "outputs").read_text(encoding="utf-8").strip().split("=", 1)[1]
        self.step("Snapshot the common ancestor with the current scanner")
        self.step("Scan Python compatibility", expected=1)
        annotations = self.step("Annotate new compatibility findings")
        self.step("Verify compatibility patch")
        self.step("Summarize compatibility results")

        changes = self.read_json("compatibility-changes.json")
        self.assertEqual(changes["scope"], ["added.py", "gone.py", "new module.py", "old module.py"])
        rename, = [item for item in changes["files"] if item["status"] == "renamed"]
        self.assertEqual((rename["before_path"], rename["after_path"]), ("old module.py", "new module.py"))
        check = self.read_json("compatibility-patch-check.json")
        self.assertEqual((check["files_checked"], check["patched_files"]), (2, ["added.py"]))
        self.assertTrue((self.output / "compatibility.diff").is_file())
        self.assertIn("::warning file=added.py,line=1,col=1,title=PY-IMP-REMOVED · Python 3.12::", annotations)

    def test_download_failure_preserves_the_current_snapshot_and_summary(self):
        (self.repo / "module.py").write_bytes(b"import tomllib\n")
        self.commit("scheduled source")
        self.runner("scheduled", "schedule")
        self.env["WORKFLOW_FIXTURE_MODE"] = "download_failure"
        self.step("Scan Python compatibility")
        self.step("Compare with the previous scheduled snapshot")
        self.step("Summarize compatibility results")

        self.assertEqual(self.read_json("compatibility-history.json")["status"], "baseline_unavailable")
        self.assertTrue((self.output / "compatibility-snapshot.json").is_file())
        self.assertEqual([run["run_number"] for run in self.read_json("compatibility-trend.json")["runs"]], [20])
        self.assertIn("run download 918", (self.output / "gh.log").read_text(encoding="utf-8"))
        self.assertIn("Chưa đọc được snapshot của lượt trước",
                      (self.output / "summary").read_text(encoding="utf-8"))

    def test_periodic_summary_links_each_side_to_its_own_commit(self):
        (self.repo / "old source.py").write_bytes(b"import tomllib\n")
        self.commit("older")
        self.runner("older", "schedule")
        self.step("Scan Python compatibility")
        self.env["WORKFLOW_FIXTURE_OLDER"] = (self.output / "compatibility-snapshot.json").as_posix()

        (self.repo / "old source.py").write_bytes(b"import asyncore\n")
        before = self.commit("previous")
        self.runner("previous", "schedule")
        self.step("Scan Python compatibility")
        self.env["WORKFLOW_FIXTURE_PREVIOUS"] = (self.output / "compatibility-snapshot.json").as_posix()

        (self.repo / "old source.py").unlink()
        (self.repo / "new source.py").write_bytes(b"\nfrom imp import reload\n")
        after = self.commit("current")
        self.runner("current", "schedule")
        self.step("Scan Python compatibility")
        self.step("Compare with the previous scheduled snapshot")
        self.step("Summarize compatibility results")

        history = self.read_json("compatibility-history.json")
        self.assertEqual((history["status"], history["baseline_run"]), ("compared", 918))
        summary = (self.output / "summary").read_text(encoding="utf-8")
        repo_url = "https://github.com/fixture/project/blob"
        self.assertIn(f"{repo_url}/{before}/old%20source.py#L1", summary)
        self.assertIn(f"{repo_url}/{after}/new%20source.py#L2", summary)
        self.assertNotIn(f"{repo_url}/{after}/old%20source.py", summary)
        trend = self.read_json("compatibility-trend.json")
        self.assertEqual([run["run_number"] for run in trend["runs"]], [17, 18, 20])
        self.assertEqual([run["counts"]["3.10"].get("PY-TOMLLIB", 0) for run in trend["runs"]], [1, 0, 0])
        self.assertIn("| 17 | 1 | 0 | 0 |", summary)
