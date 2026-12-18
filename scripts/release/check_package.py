"""Nghiệm thu ZIP ngoại tuyến hoặc ZIP gọn với mô hình đã tải trên máy."""
import argparse
import errno
import hashlib
from http.client import HTTPConnection, HTTPException
import json
import os
from pathlib import Path, PureWindowsPath
import re
import shutil
import socket
import stat
import subprocess
import sys
from tempfile import TemporaryDirectory, TemporaryFile
from time import monotonic, sleep
from uuid import uuid4
from zipfile import BadZipFile, ZipFile

from scripts.release.package_project import embedding_snapshot
from src.core.common import ROOT, DataError, load_config, redact
from src.core.runtime import INDEX_FILES


REQUIRED_FILES = {"app.py", "config.json", "setup.ps1", "run_app.cmd", "scripts/release/check_demo.py", *INDEX_FILES}
LOOPBACK = "127.0.0.1"
_LOCK_PIN = re.compile(r"([a-zA-Z0-9](?:[a-zA-Z0-9_.-]*[a-zA-Z0-9])?)\s*==\s*([a-zA-Z0-9][a-zA-Z0-9_.!+-]*)")
_READ_VERSIONS = """
from importlib import metadata
import json
import sys

versions = {}
for name in json.load(sys.stdin):
    try:
        versions[name] = metadata.version(name)
    except metadata.PackageNotFoundError:
        versions[name] = None
print(json.dumps(versions))
"""
_RUN_DEMO = """
from pathlib import Path
import sys

root = Path.cwd().resolve()
sys.path.insert(0, str(root))
from scripts.release import check_demo
from src.core.common import ROOT

if ROOT != root or Path(check_demo.__file__).resolve() != root / 'scripts/release/check_demo.py':
    raise RuntimeError('The demo loaded code outside the extracted package.')
raise SystemExit(check_demo.main(['--json']))
"""


def package_layout(archive):
    roots, files, seen = set(), set(), set()
    for member in archive.infolist():
        parts = member.orig_filename.removesuffix("/").split("/")
        if any(not part or part in (".", "..") or part.endswith((" ", "."))
               or any(ch in part for ch in '\0\\:*?"<>|') or PureWindowsPath(part).is_reserved() for part in parts):
            raise DataError("ZIP có đường dẫn không hợp lệ.")
        kind = stat.S_IFMT(member.external_attr >> 16)
        if kind not in (0, stat.S_IFREG, stat.S_IFDIR):
            raise DataError("ZIP chứa liên kết hoặc kiểu tệp không được hỗ trợ.")
        lowered = tuple(part.casefold() for part in parts)
        if lowered in seen:
            raise DataError("ZIP chứa tên tệp hoặc thư mục trùng.")
        seen.add(lowered)
        if (set(lowered[1:]) & {".env", "secrets.toml", ".git", ".venv", "__pycache__"}
                or lowered[1:4] == ("results", "experiments", "runs") or lowered[1:3] == ("results", "runs") or ".local" in lowered):
            raise DataError("ZIP chứa cấu hình riêng, môi trường cài đặt hoặc nhật ký sử dụng.")
        roots.add(parts[0])
        if not member.is_dir():
            files.add("/".join(parts[1:]))
    if len(roots) != 1:
        raise DataError("ZIP phải chứa một thư mục dự án ở cấp đầu tiên.")
    missing = REQUIRED_FILES - files
    if missing:
        raise DataError("ZIP thiếu tệp cần nghiệm thu: " + ", ".join(sorted(missing)))
    if not {"requirements.lock.txt", "requirements.txt"} & files:
        raise DataError("ZIP thiếu tệp khai báo thư viện.")
    return roots.pop(), len(files)


def package_environment(root):
    env = os.environ.copy()
    for name in ("GEMINI_API_KEY", "GOOGLE_API_KEY", "TRANSFORMERS_CACHE", "PYTORCH_TRANSFORMERS_CACHE",
                 "PYTORCH_PRETRAINED_BERT_CACHE"):
        env.pop(name, None)
    home = root / ".cache/huggingface"
    hub = str(home / "hub")
    env.update(HF_HOME=str(home), HF_HUB_CACHE=hub, HUGGINGFACE_HUB_CACHE=hub, SENTENCE_TRANSFORMERS_HOME=hub,
               HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1", RAG_CLOUD_CORPUS="0")
    return env


def run_python(python, root, code, timeout, step, *, input=None):
    try:
        return subprocess.run([str(python), "-I", "-B", "-X", "utf8", "-c", code], cwd=root,
                              env=package_environment(root), encoding="utf-8", errors="replace",
                              input=input, capture_output=True, timeout=timeout)
    except subprocess.TimeoutExpired as exc:
        raise DataError(f"Bước {step} vượt quá {timeout} giây.") from exc


def child_error(run):
    lines = (run.stderr or run.stdout).strip().splitlines()
    return lines[-1] if lines else f"mã thoát {run.returncode}"


def locked_versions(path):
    versions = {}
    seen = set()
    for number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        text = line.partition("#")[0].strip()
        if not text:
            continue
        match = _LOCK_PIN.fullmatch(text)
        if match is None:
            raise DataError(f"{path.name}:{number} cần một dòng khóa dạng tên_gói==phiên_bản.")
        name, version = match.groups()
        canonical = re.sub(r"[-_.]+", "-", name).lower()
        if canonical in seen:
            raise DataError(f"{path.name}:{number} khóa trùng thư viện {name}.")
        seen.add(canonical)
        versions[name] = version
    if not versions:
        raise DataError(f"{path.name} không chứa phiên bản đã khóa.")
    return versions


def check_dependencies(root, python, timeout):
    lock = root / "requirements.lock.txt"
    if not lock.is_file():
        return {"status": "skipped", "reason": "Gói chỉ khai báo khoảng phiên bản trong requirements.txt."}
    expected = locked_versions(lock)
    run = run_python(python, root, _READ_VERSIONS, timeout, "đọc phiên bản thư viện", input=json.dumps(list(expected)))
    if run.returncode:
        raise DataError(f"Không đọc được thư viện từ Python đã chọn. {child_error(run)}")
    try:
        installed = json.loads(run.stdout)
        if (not isinstance(installed, dict) or installed.keys() != expected.keys()
                or any(value is not None and (not isinstance(value, str) or not value) for value in installed.values())):
            raise ValueError("Dữ liệu phiên bản không hợp lệ.")
    except ValueError as exc:
        raise DataError(f"Python đã chọn trả dữ liệu thư viện không hợp lệ. {child_error(run)}") from exc

    missing = [{"package": name, "expected": pin} for name, pin in expected.items() if installed[name] is None]
    mismatched = [{"package": name, "expected": pin, "installed": installed[name]}
                  for name, pin in expected.items() if installed[name] is not None and installed[name] != pin]
    return {"status": "failed" if missing or mismatched else "passed", "lockfile": lock.name,
            "total": len(expected), "matched": len(expected) - len(missing) - len(mismatched),
            "missing": missing, "mismatched": mismatched}


def free_loopback_port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
        listener.bind((LOOPBACK, 0))
        return listener.getsockname()[1]


def read_http(port, path, timeout):
    connection = HTTPConnection(LOOPBACK, port, timeout=timeout)
    try:
        connection.request("GET", path)
        with connection.getresponse() as response:
            return response.status, response.getheader("Content-Type", ""), response.read(64 * 1024)
    finally:
        connection.close()


def wait_for_streamlit(process, port, route, timeout):
    deadline = monotonic() + timeout
    detail = "Chưa nhận được phản hồi HTTP."
    while (remaining := deadline - monotonic()) > 0:
        if (code := process.poll()) is not None:
            raise DataError(f"Streamlit thoát trước khi sẵn sàng (mã {code}). {detail}")
        try:
            health, _, body = read_http(port, f"{route}/_stcore/health", min(remaining, 1))
            detail = f"Endpoint sức khỏe trả HTTP {health}."
            if health == 200 and body.strip().lower() == b"ok" and (remaining := deadline - monotonic()) > 0:
                page, content_type, html = read_http(port, f"{route}/", min(remaining, 1))
                detail = f"Trang ứng dụng trả HTTP {page}, Content-Type {content_type or '(trống)'}."
                if page == 200 and "text/html" in content_type.lower() and b"streamlit" in html.lower():
                    if process.poll() is None:
                        return {"passed": True, "host": LOOPBACK, "port": port,
                                "health_http_status": health, "page_http_status": page}
        except (OSError, HTTPException) as exc:
            detail = str(exc)
        sleep(max(0, min(0.1, deadline - monotonic())))
    raise DataError(f"Streamlit chưa sẵn sàng sau {timeout} giây. {detail}")


def stop_streamlit(process):
    if process.poll() is None:
        try:
            process.terminate()
        except ProcessLookupError:
            pass
    try:
        process.wait(timeout=5)
    except subprocess.TimeoutExpired:
        try:
            process.kill()
        except ProcessLookupError:
            pass
        process.wait(timeout=5)


def wait_for_port_close(port):
    deadline = monotonic() + 5
    while monotonic() < deadline:
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
                # Windows may silently drop connections to a closed loopback port.
                option = getattr(socket, "SO_EXCLUSIVEADDRUSE", socket.SO_REUSEADDR)
                probe.setsockopt(socket.SOL_SOCKET, option, 1)
                probe.bind((LOOPBACK, port))
            return
        except OSError as exc:
            if exc.errno not in (errno.EADDRINUSE, errno.EACCES, getattr(errno, "WSAEACCES", errno.EACCES)):
                raise
        sleep(max(0, min(0.1, deadline - monotonic())))
    raise DataError(f"Chưa xác nhận được cổng thử {port} đã đóng sau khi dừng Streamlit.")


def check_streamlit_http(root, python, timeout):
    port = free_loopback_port()
    # A unique route prevents another local server from satisfying the probes.
    prefix = "package-check-" + uuid4().hex
    command = [str(python), "-I", "-B", "-X", "utf8", "-m", "streamlit", "run", "app.py",
               f"--server.address={LOOPBACK}", f"--server.port={port}", f"--server.baseUrlPath={prefix}",
               "--server.headless=true", "--browser.gatherUsageStats=false"]
    with TemporaryFile() as log:
        process = subprocess.Popen(command, cwd=root, env=package_environment(root), stdin=subprocess.DEVNULL,
                                   stdout=log, stderr=subprocess.STDOUT,
                                   creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        failure = None
        try:
            result = wait_for_streamlit(process, port, "/" + prefix, timeout)
        except DataError as exc:
            failure = str(exc)
        finally:
            stop_streamlit(process)
        if failure is not None:
            end = log.seek(0, os.SEEK_END)
            log.seek(max(0, end - 8192))
            tail = log.read().decode("utf-8", errors="replace").strip().splitlines()
            if tail:
                failure += "\n" + "\n".join(tail[-5:])
            raise DataError(failure)
        wait_for_port_close(port)
        return dict(result, port_closed=True)


def prepare_embedding(root, use_local_model):
    config = load_config(root)
    if (root / ".cache/huggingface/hub").exists():
        return embedding_snapshot(root, config), "bundled"
    if not use_local_model:
        raise DataError("ZIP thiếu mô hình. Dùng --use-local-model cho ZIP gọn hoặc tạo lại gói "
                        "với --include-embedding-model.")

    local = load_config(ROOT)
    if any(config.get(key) != local.get(key) for key in ("embedding_model", "embedding_revision")):
        raise DataError("Tên hoặc phiên bản mô hình trong ZIP khác cấu hình trên máy.")
    try:
        source = embedding_snapshot(ROOT, local)
    except DataError as exc:
        raise DataError("Thiếu mô hình trên máy. Chạy .\\setup.ps1 -DownloadModel trước khi kiểm tra ZIP gọn.") from exc
    # Give the extracted app an isolated copy, never the user's writable cache.
    shutil.copytree(source, root / source.relative_to(ROOT))
    return embedding_snapshot(root, config), "local_copy"


def check_package(path, python, timeout, *, use_local_model=False):
    with TemporaryDirectory(prefix="rag-package-") as temporary:
        destination = Path(temporary) / "Unpacked App"
        with path.open("rb") as bundle:
            checksum = hashlib.file_digest(bundle, "sha256").hexdigest()
            bundle.seek(0)
            with ZipFile(bundle) as archive:
                project, count = package_layout(archive)
                archive.extractall(destination)
        result = {"package": path.name, "sha256": checksum, "python": str(python), "files": count}
        root = destination / project
        snapshot, result["embedding_source"] = prepare_embedding(root, use_local_model)
        result["embedding_snapshot"] = snapshot.relative_to(root).as_posix()
        result["dependencies"] = check_dependencies(root, python, timeout)
        if result["dependencies"]["status"] == "failed":
            return dict(result, passed=False)
        try:
            result["server"] = check_streamlit_http(root, python, timeout)
        except (DataError, OSError, subprocess.TimeoutExpired) as exc:
            return dict(result, passed=False, server={"passed": False, "error": redact(str(exc))})
        run = run_python(python, root, _RUN_DEMO, timeout, "nghiệm thu giao diện")
        try:
            demo = json.loads(run.stdout)
            if (not isinstance(demo, dict) or type(demo.get("passed")) is not int
                    or type(demo.get("total")) is not int or not 0 <= demo["passed"] <= demo["total"]
                    or demo["total"] == 0 or not isinstance(demo.get("checks"), list)
                    or len(demo["checks"]) != demo["total"]):
                raise ValueError("Báo cáo kiểm tra không hợp lệ.")
        except ValueError as exc:
            raise DataError(f"Không nhận được báo cáo từ bản giải nén. {child_error(run)}") from exc
        result.update(passed=run.returncode == 0 and demo["passed"] == demo["total"], demo=demo)
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip", type=Path, help="Đường dẫn ZIP bàn giao do scripts.release.package_project tạo.")
    parser.add_argument("--use-local-model", action="store_true",
                        help="Cho phép ZIP gọn dùng bản sao mô hình cùng phiên bản đã tải trên máy.")
    parser.add_argument("--python", type=Path, default=Path(sys.executable), help="Python đã cài thư viện của dự án.")
    parser.add_argument("--timeout", type=int, default=300, help="Số giây chờ tối đa cho mỗi bước chạy Python.")
    args = parser.parse_args(argv)
    if args.timeout <= 0:
        parser.error("--timeout phải là số giây dương.")
    try:
        result = check_package(args.zip.resolve(), args.python.resolve(), args.timeout,
                               use_local_model=args.use_local_model)
    except (BadZipFile, DataError, KeyError, OSError, RuntimeError, ValueError) as exc:
        result = {"package": args.zip.name, "passed": False, "error": str(exc)}
    print(json.dumps(redact(result), ensure_ascii=False, indent=2))
    return int(not result["passed"])


if __name__ == "__main__":
    raise SystemExit(main())
