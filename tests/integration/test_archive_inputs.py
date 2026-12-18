import argparse
from contextlib import redirect_stderr
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from scripts.audit import check_choice_coverage, review_saved_version_differences
from scripts.audit.paths import require_archive_inputs
from scripts.build import prepare_iso8601_controls


class ArchiveInputTests(unittest.TestCase):
    def test_existing_files_are_accepted(self):
        with tempfile.TemporaryDirectory() as tmp, patch("scripts.audit.paths.ROOT", Path(tmp)):
            path = Path(tmp) / "input.json"
            path.write_text("{}")
            require_archive_inputs(argparse.ArgumentParser(), path, "input.json")

    def test_missing_inputs_stop_before_output_creation(self):
        with tempfile.TemporaryDirectory() as tmp, patch("scripts.audit.paths.ROOT", Path(tmp)):
            out = Path(tmp) / "output"
            for module, args, missing in (
                (check_choice_coverage, [], "expanded28_runs_20261126.jsonl"),
                (prepare_iso8601_controls, [], "current_behavior_coverage_20261128.json"),
                (review_saved_version_differences, ["review"], "deprecation_scope_20261127.json"),
                (review_saved_version_differences, ["matrix"], "review_manifest.json"),
            ):
                with (self.subTest(module=module.__name__, args=args),
                      patch.object(review_saved_version_differences, "OUT", out),
                      patch("sys.argv", [module.__name__, *args, "--out", str(out)]),
                      redirect_stderr(io.StringIO()) as error, self.assertRaises(SystemExit) as stop):
                    module.main()
                self.assertEqual(stop.exception.code, 2)
                self.assertIn(missing, error.getvalue())
                self.assertFalse(out.exists())
