from contextlib import redirect_stdout
import io
import json
import unittest
from unittest.mock import patch

from scripts.release import check_demo
from src.core.common import DataError


class DemoCommandTests(unittest.TestCase):
    def test_demo_pipeline_uses_selected_config_for_questions_and_retries(self):
        checks = check_demo.DemoChecks(45, None)
        config = {"pilot_312": True, "stdlib_312": True}
        with patch.object(check_demo, "load_config", return_value={"pilot_312": False}):
            self.assertFalse(checks.pipeline().config["pilot_312"])
            for factory in (None, lambda: object()):
                pipeline = checks.pipeline(config=config, retriever_factory=factory)
                self.assertEqual(pipeline.config, config)
                self.assertIsNot(pipeline.config, config)

    def test_json_keeps_all_results_and_returns_failure_if_any_flow_fails(self):
        rows = [{"name": "Tra cứu nguồn", "passed": True, "detail": "Tìm được nguồn.", "seconds": 0.1},
                {"name": "Hỏi đáp", "passed": False, "detail": "Thiếu nguồn.", "seconds": 0.2}]
        output = io.StringIO()
        with patch.object(check_demo, "run_acceptance", return_value=rows) as run, redirect_stdout(output):
            self.assertEqual(check_demo.main(["--json", "--timeout", "45"]), 1)
        run.assert_called_once_with(45)
        report = json.loads(output.getvalue())
        self.assertEqual((report["passed"], report["total"], report["checks"]), (1, 2, rows))

    def test_text_reports_success_and_returns_zero(self):
        rows = [{"name": "Khởi động", "passed": True, "detail": "Mở được app.", "seconds": 0.1}]
        output = io.StringIO()
        with patch.object(check_demo, "run_acceptance", return_value=rows), redirect_stdout(output):
            self.assertEqual(check_demo.main([]), 0)
        self.assertIn("Đạt 1/1", output.getvalue())

    def test_setup_failure_still_produces_json_and_redacts_credentials(self):
        output = io.StringIO()
        with (patch.dict("os.environ", {"GEMINI_API_KEY": "test-key-only"}),
              patch.object(check_demo, "run_acceptance", side_effect=DataError("Lỗi test-key-only")),
              redirect_stdout(output)):
            self.assertEqual(check_demo.main(["--json"]), 1)
        report = json.loads(output.getvalue())
        self.assertEqual(report["checks"][0]["detail"], "Lỗi [REDACTED]")
        self.assertEqual((report["passed"], report["total"]), (0, 1))
