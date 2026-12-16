import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

from scripts.release.package_project import contains_secret, main
from src.core.common import DataError, write_json
from tests.fixtures import CONFIG


class PackageTests(unittest.TestCase):
    def test_local_reports_are_excluded_but_the_active_index_is_bundled(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "app"
            (root / ".git").mkdir(parents=True)
            report = "results/audits/public.json"
            index = "data/corpus/index/meta.json"
            for name in (report, index, "results/audits/private.json", "data/corpus/history_review_draft.json"):
                write_json(root / name, {})
            bundle = Path(tmp) / "release.zip"
            with patch("scripts.release.package_project.ROOT", root), patch(
                "scripts.release.package_project.subprocess.check_output", return_value=(report + "\0").encode()
            ), patch("sys.argv", ["package_project", "--out", str(bundle)]):
                main()
            with ZipFile(bundle) as archive:
                self.assertEqual(set(archive.namelist()), {"app/" + report, "app/" + index})

    def test_no_git_or_manifest_excludes_all_local_reports(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "app"
            for name in ("docs/notes.json", "results/experiments/private.json", "config.json"):
                write_json(root / name, {})
            bundle = Path(tmp) / "release.zip"
            with patch("scripts.release.package_project.ROOT", root), patch(
                "sys.argv", ["package_project", "--out", str(bundle)]
            ):
                main()
            with ZipFile(bundle) as archive:
                self.assertEqual(archive.namelist(), ["app/config.json"])

    def test_cloud_mode_and_bundled_workflow_tests_keep_their_input_files(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "app"
            workflow = root / ".github/workflows/compatibility.yml"
            workflow.parent.mkdir(parents=True)
            workflow.write_text("name: Python compatibility", encoding="utf-8")
            write_json(root / "cloud_corpus.json", {"fixture": True})
            bundle = Path(temporary) / "release.zip"
            with patch("scripts.release.package_project.ROOT", root), patch("sys.argv", ["package_project", "--out", str(bundle)]):
                main()
            with ZipFile(bundle) as archive:
                for file in (workflow, root / "cloud_corpus.json"):
                    self.assertEqual(archive.read("app/" + file.relative_to(root).as_posix()), file.read_bytes())

    def test_staging_and_baseline_corpus_snapshots_are_not_duplicated_in_bundle(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "app"
            snapshot = root / "data/corpus/corpora/full/data/sources/raw/private.html"
            snapshot.parent.mkdir(parents=True)
            snapshot.write_text("SNAPSHOT_NOT_ACTIVE_DATA", encoding="utf-8")
            (root / "data/corpus/chunks.jsonl").write_text("active corpus", encoding="utf-8")
            attributes = b"*.ps1 text eol=crlf\n*.py text eol=lf\n"
            (root / ".gitattributes").write_bytes(attributes)
            target = Path(temporary) / "bundle.zip"
            with patch("scripts.release.package_project.ROOT", root), patch("sys.argv", ["package_project", "--out", str(target)]):
                main()
            with ZipFile(target) as archive:
                self.assertIn("app/data/corpus/chunks.jsonl", archive.namelist())
                self.assertEqual(archive.read("app/.gitattributes"), attributes)
                self.assertFalse(any("/data/corpus/corpora/" in name for name in archive.namelist()))

    def test_private_application_history_is_excluded_from_bundle(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "app"
            history = root / ".local/application.jsonl"
            history.parent.mkdir(parents=True)
            history.write_text('{"question":"PRIVATE_SYNTHETIC_QUESTION"}\n', encoding="utf-8")
            (root / "app.py").write_text("# synthetic app", encoding="utf-8")
            (root / "results").mkdir()
            manifest = root / "scripts/release/published_files.txt"
            manifest.parent.mkdir(parents=True)
            manifest.write_text("results/public-check.json\n", encoding="utf-8")
            (root / "results/private.json").write_text("PRIVATE_SYNTHETIC_QUESTION", encoding="utf-8")
            (root / "results/public-check.json").write_text("{}", encoding="utf-8")
            target = Path(tmp) / "bundle.zip"
            with patch("scripts.release.package_project.ROOT", root), patch("sys.argv", ["package_project", "--out", str(target)]):
                main()
            with ZipFile(target) as archive:
                self.assertIn("app/results/public-check.json", archive.namelist())
                self.assertNotIn("app/.local/application.jsonl", archive.namelist())
                self.assertFalse(any("/results/experiments/runs/" in name for name in archive.namelist()))
                self.assertFalse(any(b"PRIVATE_SYNTHETIC_QUESTION" in archive.read(name) for name in archive.namelist()))

    def test_secret_spanning_scan_blocks_is_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "fixture.bin"
            secret = b"synthetic-secret"
            path.write_bytes(b"x" * (1024 * 1024 - 4) + secret + b"more")
            self.assertTrue(contains_secret(path, [secret]))
            self.assertFalse(contains_secret(path, [b"absent-value"]))

    def test_embedding_option_only_adds_the_pinned_snapshot(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "app"
            root.mkdir()
            write_json(root / "config.json", dict(CONFIG, embedding_model="example/model", embedding_revision="fixed"))
            (root / "app.py").write_text("# synthetic app", encoding="utf-8")
            (root / ".env").write_text("GEMINI_API_KEY=synthetic-package-secret", encoding="utf-8")
            (root / ".venv").mkdir()
            (root / ".venv/private.txt").write_text("runtime", encoding="utf-8")
            snapshot = root / ".cache/huggingface/hub/models--example--model/snapshots/fixed"
            snapshot.mkdir(parents=True)
            (snapshot / "model.safetensors").write_bytes(b"synthetic model fixture")
            (snapshot / "modules.json").write_text("[]", encoding="utf-8")
            (root / ".cache/incomplete").write_bytes(b"excluded")
            for include in (False, True):
                out = Path(tmp) / f"bundle-{include}.zip"
                args = ["package_project", "--out", str(out)]
                if include:
                    args.append("--include-embedding-model")
                with patch("scripts.release.package_project.ROOT", root), patch("sys.argv", args), patch.dict(
                        os.environ, {"GEMINI_API_KEY": "synthetic-package-secret"}):
                    main()
                    with self.assertRaises(DataError):
                        main()
                with ZipFile(out) as archive:
                    names = archive.namelist()
                    self.assertIsNone(archive.testzip())
                    self.assertIn("app/app.py", names)
                    self.assertFalse(any("/.env" in name or "/.venv/" in name or "incomplete" in name for name in names))
                    model_names = [name for name in names if "/.cache/" in name]
                    self.assertEqual(len(model_names), 2 if include else 0)
                    self.assertTrue(all("/snapshots/fixed/" in name for name in model_names))
