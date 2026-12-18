from contextlib import redirect_stdout
import errno
import io
import json
from pathlib import Path
import stat
import subprocess
import tempfile
import unittest
from unittest.mock import MagicMock, Mock, call, patch
from zipfile import ZipFile, ZipInfo

from scripts.release.check_package import (REQUIRED_FILES, check_package, check_streamlit_http, main, package_layout,
                                   stop_streamlit, wait_for_port_close, wait_for_streamlit)
from src.core.common import DataError, file_hash
from tests.fixtures import CONFIG


PINS = {"Example_One": "1.2.0", "Example-Two": "2.0.0"}
ENDPOINTS_OK = {"passed": True, "host": "127.0.0.1", "port": 37123, "health_http_status": 200, "page_http_status": 200}
SERVER_OK = dict(ENDPOINTS_OK, port_closed=True)


def make_bundle(path, model=True, lock="\ufeff# fixture\nExample_One==1.2.0\n\nExample-Two == 2.0.0 # pinned\n"):
    config = dict(CONFIG, embedding_model="example/model", embedding_revision="fixed")
    with ZipFile(path, "w") as archive:
        for name in REQUIRED_FILES:
            archive.writestr("app/" + name, json.dumps(config) if name == "config.json" else "fixture")
        if lock is None:
            archive.writestr("app/requirements.txt", "example-one>=1\n")
        else:
            archive.writestr("app/requirements.lock.txt", lock)
        if model:
            for name in ("model.safetensors", "modules.json"):
                archive.writestr("app/.cache/huggingface/hub/models--example--model/snapshots/fixed/" + name, "fixture")


class PackageAcceptanceTests(unittest.TestCase):
    def test_slim_bundle_uses_an_isolated_local_copy_only_on_request(self):
        with tempfile.TemporaryDirectory() as tmp:
            local = Path(tmp) / "local"
            bundle = Path(tmp) / "slim.zip"
            make_bundle(bundle)
            with ZipFile(bundle) as z:
                z.extractall(local)
            local = local / "app"
            make_bundle(bundle, model=False)
            checksum = file_hash(bundle)
            model = Path(".cache/huggingface/hub/models--example--model/snapshots/fixed/model.safetensors")

            def demo(python, root, *args):
                self.assertEqual((root / model).read_text(), "fixture")
                (root / model).write_text("changed")
                return subprocess.CompletedProcess([], 0, '{"passed":1,"total":1,"checks":[{}]}', "")

            with (patch("scripts.release.check_package.ROOT", local),
                  patch("scripts.release.check_package.check_dependencies", return_value={"status": "passed"}),
                  patch("scripts.release.check_package.check_streamlit_http", return_value=SERVER_OK),
                  patch("scripts.release.check_package.run_python", side_effect=demo),
                  redirect_stdout(io.StringIO()) as output):
                self.assertEqual(main([str(bundle), "--use-local-model"]), 0)
            self.assertEqual(json.loads(output.getvalue())["embedding_source"], "local_copy")
            self.assertEqual((local / model).read_text(), "fixture")
            self.assertEqual(file_hash(bundle), checksum)

    def test_local_model_cannot_replace_wrong_revision_or_partial_bundle(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            bundle = root / "slim.zip"
            make_bundle(bundle, model=False)
            config = dict(CONFIG, embedding_model="example/model", embedding_revision="wrong")
            (root / "config.json").write_text(json.dumps(config))
            with patch("scripts.release.check_package.ROOT", root):
                with self.assertRaisesRegex(DataError, "phiên bản"):
                    check_package(bundle, "test-python", 45, use_local_model=True)
                with ZipFile(bundle, "a") as z:
                    z.writestr("app/.cache/huggingface/hub/partial.json", "{}")
                with self.assertRaisesRegex(DataError, "snapshot"):
                    check_package(bundle, "test-python", 45, use_local_model=True)

    def test_paths_private_data_and_archive_aliases_are_rejected_before_extraction(self):
        link = ZipInfo("app/link")
        link.create_system = 3
        link.external_attr = (stat.S_IFLNK | 0o777) << 16
        backslash = ZipInfo("app/placeholder")
        backslash.filename = "app/dir\\file"
        for name, reason in (("app/../outside.py", "đường dẫn"), (backslash, "đường dẫn"),
                             ("app/CON.txt", "đường dẫn"), ("app/data/next ", "đường dẫn"),
                             ("app/.local/application.jsonl", "nhật ký"), ("app/.ENV", "cấu hình"),
                             ("app/APP.py", "trùng"), (link, "liên kết")):
            with self.subTest(name=name):
                content = io.BytesIO()
                with ZipFile(content, "w") as archive:
                    archive.writestr("app/app.py", "fixture")
                    archive.writestr(name, "fixture")
                with ZipFile(content) as archive, self.assertRaisesRegex(DataError, reason):
                    package_layout(archive)

    def test_child_uses_extracted_code_and_pinned_cache_in_an_isolated_process(self):
        report = {"passed": 1, "total": 1, "checks": [{"passed": True}]}
        with tempfile.TemporaryDirectory() as temporary:
            bundle = Path(temporary) / "bundle.zip"
            make_bundle(bundle)
            checksum = file_hash(bundle)
            extracted = []

            def run(command, *, cwd, env, input, **options):
                extracted.append(cwd)
                self.assertEqual(cwd.parent.name, "Unpacked App")
                self.assertTrue((cwd / "scripts/release/check_demo.py").is_file())
                self.assertEqual(command[:5], ["test-python", "-I", "-B", "-X", "utf8"])
                self.assertEqual(Path(env["HF_HUB_CACHE"]), cwd / ".cache/huggingface/hub")
                self.assertEqual(env["HF_HUB_OFFLINE"], "1")
                self.assertNotIn("GEMINI_API_KEY", env)
                self.assertNotIn("TRANSFORMERS_CACHE", env)
                self.assertEqual(options["timeout"], 45)
                if input is not None:
                    self.assertEqual(json.loads(input), list(PINS))
                    return subprocess.CompletedProcess(command, 0, json.dumps(PINS), "")
                return subprocess.CompletedProcess(command, 0, json.dumps(report), "")

            with (patch.dict("os.environ", {"GEMINI_API_KEY": "fixture-secret", "HF_HUB_CACHE": "unrelated-cache",
                                           "TRANSFORMERS_CACHE": "unrelated-cache"}),
                  patch("scripts.release.check_package.check_streamlit_http", return_value=SERVER_OK) as http,
                  patch("scripts.release.check_package.subprocess.run", side_effect=run)):
                result = check_package(bundle, "test-python", 45)
            self.assertTrue(result["passed"])
            self.assertEqual(result["sha256"], checksum)
            self.assertEqual(file_hash(bundle), checksum)
            self.assertTrue(result["embedding_snapshot"].endswith("/snapshots/fixed"))
            self.assertEqual(result["dependencies"]["matched"], 2)
            self.assertEqual(result["dependencies"]["status"], "passed")
            self.assertEqual(result["server"], SERVER_OK)
            http.assert_called_once_with(extracted[0], "test-python", 45)
            self.assertEqual(extracted, [extracted[0], extracted[0]])
            self.assertFalse(extracted[0].exists())

    def test_package_without_its_own_model_fails_before_running_demo(self):
        with tempfile.TemporaryDirectory() as temporary:
            bundle = Path(temporary) / "bundle.zip"
            make_bundle(bundle, model=False)
            output = io.StringIO()
            with patch("scripts.release.check_package.subprocess.run") as run, redirect_stdout(output):
                self.assertEqual(main([str(bundle)]), 1)
            self.assertIn("--include-embedding-model", json.loads(output.getvalue())["error"])
            run.assert_not_called()

    def test_failed_demo_preserves_each_check_in_the_report(self):
        with tempfile.TemporaryDirectory() as temporary:
            bundle = Path(temporary) / "bundle.zip"
            make_bundle(bundle)
            report = {"passed": 0, "total": 1, "checks": [{"name": "startup", "passed": False}]}
            completed = [subprocess.CompletedProcess([], 0, json.dumps(PINS), ""),
                         subprocess.CompletedProcess([], 1, json.dumps(report), "")]
            output = io.StringIO()
            with (patch("scripts.release.check_package.subprocess.run", side_effect=completed),
                  patch("scripts.release.check_package.check_streamlit_http", return_value=SERVER_OK), redirect_stdout(output)):
                self.assertEqual(main([str(bundle)]), 1)
            self.assertEqual(json.loads(output.getvalue())["demo"], report)

    def test_server_failure_keeps_preflight_results_and_skips_demo(self):
        with tempfile.TemporaryDirectory() as temporary:
            bundle = Path(temporary) / "bundle.zip"
            make_bundle(bundle)
            metadata = subprocess.CompletedProcess([], 0, json.dumps(PINS), "")
            output = io.StringIO()
            with (patch("scripts.release.check_package.subprocess.run", return_value=metadata) as run,
                  patch("scripts.release.check_package.check_streamlit_http", side_effect=DataError("Lỗi cổng thử")),
                  redirect_stdout(output)):
                self.assertEqual(main([str(bundle)]), 1)
            run.assert_called_once()
            report = json.loads(output.getvalue())
            self.assertEqual(report["dependencies"]["status"], "passed")
            self.assertEqual(report["server"], {"passed": False, "error": "Lỗi cổng thử"})
            self.assertNotIn("demo", report)

    def test_missing_and_mismatched_distributions_stop_before_demo(self):
        with tempfile.TemporaryDirectory() as temporary:
            bundle = Path(temporary) / "bundle.zip"
            make_bundle(bundle)
            installed = {"Example_One": None, "Example-Two": "2.0.0+cpu"}
            metadata = subprocess.CompletedProcess([], 0, json.dumps(installed), "")
            output = io.StringIO()
            with (patch("scripts.release.check_package.subprocess.run", return_value=metadata) as run,
                  patch("scripts.release.check_package.check_streamlit_http") as http, redirect_stdout(output)):
                self.assertEqual(main([str(bundle), "--python", "isolated-python"]), 1)
            run.assert_called_once()
            http.assert_not_called()
            self.assertEqual(Path(run.call_args.args[0][0]).name, "isolated-python")
            self.assertEqual(json.loads(run.call_args.kwargs["input"]), list(PINS))
            report = json.loads(output.getvalue())
            self.assertNotIn("demo", report)
            self.assertEqual(report["dependencies"], {
                "status": "failed", "lockfile": "requirements.lock.txt", "total": 2, "matched": 0,
                "missing": [{"package": "Example_One", "expected": "1.2.0"}],
                "mismatched": [{"package": "Example-Two", "expected": "2.0.0", "installed": "2.0.0+cpu"}],
            })

    def test_malformed_or_duplicate_pins_are_reported_before_starting_python(self):
        with tempfile.TemporaryDirectory() as temporary:
            bundle = Path(temporary) / "bundle.zip"
            for lock, error in (("\nThing>=1\n", "requirements.lock.txt:2"),
                                ("Example_One==1.2\nexample-one==1.2\n", "khóa trùng"),
                                ("# empty\n", "không chứa phiên bản")):
                with self.subTest(lock=lock), patch("scripts.release.check_package.subprocess.run") as run:
                    make_bundle(bundle, lock=lock)
                    with self.assertRaisesRegex(DataError, error):
                        check_package(bundle, "test-python", 45)
                    run.assert_not_called()

    def test_old_bundle_with_requirement_ranges_still_runs_demo_with_explicit_skip(self):
        with tempfile.TemporaryDirectory() as temporary:
            bundle = Path(temporary) / "older.zip"
            make_bundle(bundle, lock=None)
            report = {"passed": 1, "total": 1, "checks": [{"passed": True}]}
            completed = subprocess.CompletedProcess([], 0, json.dumps(report), "")
            with (patch("scripts.release.check_package.subprocess.run", return_value=completed) as run,
                  patch("scripts.release.check_package.check_streamlit_http", return_value=SERVER_OK)):
                result = check_package(bundle, "test-python", 45)
            run.assert_called_once()
            self.assertIsNone(run.call_args.kwargs["input"])
            self.assertTrue(result["passed"])
            self.assertEqual(result["dependencies"]["status"], "skipped")


class ServerProbeTests(unittest.TestCase):
    def test_waits_until_health_and_the_correct_html_are_served(self):
        process = Mock()
        process.poll.return_value = None
        responses = [(503, "text/plain", b"wait"), (200, "text/plain", b"ok"),
                     (200, "text/html", b"another page"), (200, "text/plain", b"ok"),
                     (200, "text/html; charset=utf-8", b"<title>Streamlit</title>")]
        with (patch("scripts.release.check_package.read_http", side_effect=responses) as http,
              patch("scripts.release.check_package.sleep")):
            result = wait_for_streamlit(process, 37123, "/probe", 5)
        self.assertEqual(result, ENDPOINTS_OK)
        self.assertEqual([entry.args[1] for entry in http.call_args_list],
                         ["/probe/_stcore/health", "/probe/_stcore/health", "/probe/",
                          "/probe/_stcore/health", "/probe/"])

    def test_exit_and_deadline_fail_with_a_stage_specific_error(self):
        process = Mock()
        process.poll.return_value = 3
        with patch("scripts.release.check_package.read_http") as http, self.assertRaisesRegex(DataError, "mã 3"):
            wait_for_streamlit(process, 37123, "/probe", 5)
        http.assert_not_called()
        process.poll.return_value = None
        with (patch("scripts.release.check_package.monotonic", side_effect=[0.0, 0.0, 3.0, 3.0]),
              patch("scripts.release.check_package.sleep"),
              patch("scripts.release.check_package.read_http", return_value=(503, "text/plain", b"pending")),
              self.assertRaisesRegex(DataError, "sau 3 giây.*503")):
            wait_for_streamlit(process, 37123, "/probe", 3)

    def test_launch_is_loopback_only_and_reports_logs_before_stopping(self):
        root = Path("extracted app")
        for failure in (None, DataError("HTTP không phản hồi")):
            with self.subTest(failure=failure):
                process = Mock()
                process.poll.return_value = None

                def launch(command, **options):
                    self.assertEqual(command[5:9], ["-m", "streamlit", "run", "app.py"])
                    self.assertIn("--server.address=127.0.0.1", command)
                    self.assertIn("--server.port=37123", command)
                    self.assertEqual(options["cwd"], root)
                    self.assertEqual(options["env"]["HF_HUB_OFFLINE"], "1")
                    options["stdout"].write(b"sample startup diagnostic\n")
                    return process

                with (patch("scripts.release.check_package.free_loopback_port", return_value=37123),
                      patch("scripts.release.check_package.subprocess.Popen", side_effect=launch) as start,
                      patch("scripts.release.check_package.wait_for_streamlit", return_value=ENDPOINTS_OK, side_effect=failure) as wait,
                      patch("scripts.release.check_package.wait_for_port_close") as closed):
                    if failure:
                        with self.assertRaisesRegex(DataError, "sample startup diagnostic"):
                            check_streamlit_http(root, "fixture-python", 5)
                        closed.assert_not_called()
                    else:
                        self.assertEqual(check_streamlit_http(root, "fixture-python", 5), SERVER_OK)
                        closed.assert_called_once_with(37123)
                route = wait.call_args.args[2]
                self.assertIn(f"--server.baseUrlPath={route.removeprefix('/')}", start.call_args.args[0])
                process.terminate.assert_called_once_with()
                process.wait.assert_called_once_with(timeout=5)

    def test_shutdown_kills_only_its_process_when_terminate_times_out(self):
        process = Mock()
        process.poll.return_value = None
        process.wait.side_effect = [subprocess.TimeoutExpired("streamlit", 5), 0]
        stop_streamlit(process)
        self.assertEqual(process.method_calls, [call.poll(), call.terminate(), call.wait(timeout=5),
                                                call.kill(), call.wait(timeout=5)])

    def test_port_closure_waits_until_the_loopback_port_can_be_bound_again(self):
        probe = MagicMock().__enter__.return_value
        probe.bind.side_effect = [OSError(errno.EADDRINUSE, "busy"), None]
        listener = MagicMock()
        listener.__enter__.return_value = probe
        with (patch("scripts.release.check_package.socket.socket", return_value=listener) as socket_factory,
              patch("scripts.release.check_package.sleep")):
            wait_for_port_close(37123)
        self.assertEqual(socket_factory.call_count, 2)
        self.assertEqual(probe.bind.call_args_list, [call(("127.0.0.1", 37123))] * 2)
        self.assertEqual(listener.__exit__.call_count, 2)
