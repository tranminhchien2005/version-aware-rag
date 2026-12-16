"""Validate a source diff in a disposable tree and compare compatibility scans."""
import os
from pathlib import Path, PurePosixPath, PureWindowsPath
import subprocess
from tempfile import TemporaryDirectory

from .compatibility_archives import (MAX_ARCHIVE_BYTES, MAX_ARCHIVE_MIB, MAX_SOURCE_FILES, ScanBudget,
                                     decode_python_source, scan_archive)
from .compatibility_exports import compare_findings, finding_entries
from .compatibility_report import CompatibilityReport
from .compatibility_rules import TARGETS


def _git_apply(directory, diff, *options):
    env = {key: value for key, value in os.environ.items() if not key.upper().startswith("GIT_")}
    env.update(GIT_CEILING_DIRECTORIES=str(directory.parent), GIT_CONFIG_NOSYSTEM="1",
               GIT_CONFIG_GLOBAL=os.devnull)
    result = subprocess.run(["git", "apply", *options, "--whitespace=nowarn", "-"], cwd=directory,
                            env=env, input=diff, capture_output=True, timeout=30)
    if result.returncode:
        raise ValueError(result.stderr.decode("utf-8", errors="replace").strip() or "Git không áp được diff.")
    return result.stdout


def _patch_paths(directory, diff, files):
    if _git_apply(directory, diff, "--summary").strip():
        raise ValueError("Diff cần sửa nội dung của tệp Python đã có trong phạm vi quét.")
    paths = set()
    output = _git_apply(directory, diff, "--numstat", "-z")
    for line in output.split(b"\0"):
        if not line:
            continue
        added, removed, name = line.split(b"\t", 2)
        path = name.decode("utf-8")
        if path not in files or not (added.isdigit() and removed.isdigit()):
            raise ValueError(f"Diff chạm tệp ngoài phạm vi quét hoặc có thay đổi nhị phân. {path}")
        paths.add(path)
    if not paths:
        raise ValueError("Diff không có thay đổi tệp Python để kiểm tra.")
    return sorted(paths)


def _archive_sources(path, archive_report):
    members = {}
    with path.open("rb") as stream:
        scan_archive(archive_report, str(path), stream, os.fstat(stream.fileno()).st_size, members=members)
    seen = set()
    for name in members:
        member = PurePosixPath(name)
        if (member.is_absolute() or ".." in member.parts or any(char in name for char in "\\:\0\r\n\t")
                or any(PureWindowsPath(part).is_reserved() or part.endswith((".", " ")) for part in member.parts)
                or name.casefold() in seen):
            archive_report.error(f"{path}!/{name}", "Đường dẫn ZIP không thể sao chép an toàn để kiểm tra bản vá.")
        seen.add(name.casefold())
    return members


def _scan_copy(directory, files, native_syntax):
    report = CompatibilityReport("all", native_syntax=native_syntax)
    for name in sorted(files):
        path = directory / name
        report.add_file(str(path), lambda: decode_python_source(path.read_bytes()))
    return report.to_dict()


def _scan_errors(result, scan, directory, stage):
    result["errors"].extend(dict(error, path=Path(error["path"]).relative_to(directory).as_posix(), stage=stage)
                            for error in scan["errors"])


def _new_report(patch_name):
    return {"patch": str(patch_name), "status": "error", "applies": False,
            "files_checked": 0, "patched_files": [], "targets": [], "errors": []}


def check_patch(patch_path, paths, root, *, native_syntax=None):
    """Return a patch-check report and exit 0 on success, 1 on regressions or 2 on errors."""
    result = _new_report(patch_path)
    if native_syntax is not None:
        result["syntax_parsers"] = native_syntax.versions
    stage = "input"
    path = patch_path
    try:
        diff = patch_path.read_bytes()
        with TemporaryDirectory(prefix="python-compatibility-") as folder:
            directory = Path(folder).resolve()
            archives = [path for path in paths if path.suffix.lower() == ".zip"]
            if archives:
                if len(paths) != 1:
                    raise ValueError("Kiểm tra bản vá cần một ZIP riêng hoặc các tệp Python cùng gốc.")
                path = archives[0]
                archive_report = CompatibilityReport("all", native_syntax=native_syntax)
                files = _archive_sources(path, archive_report)
                if archive_report.errors:
                    result["errors"].extend(dict(error, stage=stage) for error in archive_report.errors)
                    return 2, result
                for name, data in files.items():
                    copy = directory / name
                    copy.parent.mkdir(parents=True, exist_ok=True)
                    copy.write_bytes(data)
            else:
                files = {}
                for path in paths:
                    name = path.relative_to(root).as_posix()
                    copy = directory / name
                    copy.parent.mkdir(parents=True, exist_ok=True)
                    copy.write_bytes(path.read_bytes())
                    files[name] = None

            result["files_checked"] = len(files)
            stage, path = "apply", patch_path
            result["patched_files"] = _patch_paths(directory, diff, files)
            _git_apply(directory, diff, "--check")
            result["applies"] = True
            before = _scan_copy(directory, files, native_syntax)
            if before["errors"]:
                _scan_errors(result, before, directory, "before")
                return 2, result
            _git_apply(directory, diff)
            if any(not (directory / name).is_file() or (directory / name).is_symlink() for name in files):
                raise ValueError("Sau khi áp diff, phạm vi tệp Python đã thay đổi.")
            after = _scan_copy(directory, files, native_syntax)
            if after["errors"]:
                _scan_errors(result, after, directory, "after")
                return 2, result
            previous = finding_entries(before, directory)
            current = finding_entries(after, directory)
            changes = compare_findings(previous, current)
            for version in TARGETS:
                target = {key: [row for row in rows if row["target_version"] == version]
                          for key, rows in changes.items()}
                target.update(target_version=version, before_count=len(target["persistent"]) + len(target["resolved"]),
                              after_count=len(target["persistent"]) + len(target["introduced"]))
                result["targets"].append(target)
            result["status"] = "regression" if changes["introduced"] else "passed"
            return int(bool(changes["introduced"])), result
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        result["errors"].append({"path": str(path), "message": str(exc), "stage": stage})
        return 2, result


def check_uploaded_patch(patch_name, diff, sources):
    """Check an uploaded diff against raw source bytes or a single ZIP."""
    result = _new_report(patch_name)
    name = patch_name
    try:
        if len(diff) > MAX_ARCHIVE_BYTES:
            raise ValueError(f"Tệp diff vượt quá {MAX_ARCHIVE_MIB} MiB.")
        if not sources or len(sources) > MAX_SOURCE_FILES:
            raise ValueError(f"Chọn từ 1 đến {MAX_SOURCE_FILES} tệp mã nguồn.")
        if len(sources) != 1 and any(name.lower().endswith(".zip") for name, _ in sources):
            raise ValueError("Chọn một ZIP riêng hoặc các tệp Python.")
        budget = ScanBudget()
        names = set()
        with TemporaryDirectory(prefix="python-compatibility-upload-") as folder:
            root = Path(folder) / "source"
            root.mkdir()
            paths = []
            for name, content in sources:
                path = PureWindowsPath(name)
                if (path.suffix.lower() not in (".py", ".zip") or path.name != name or path.is_reserved()
                        or any(char in '<>:"/\\|?*' or ord(char) < 32 for char in name)):
                    raise ValueError("Tên tệp mã nguồn không hợp lệ.")
                if name.casefold() in names:
                    raise ValueError("Tên tệp bị trùng. Dùng một ZIP để giữ đường dẫn thư mục.")
                names.add(name.casefold())
                if path.suffix.lower() == ".py":
                    if error := budget.reserve(len(content)):
                        raise ValueError(error)
                elif len(content) > MAX_ARCHIVE_BYTES:
                    raise ValueError(f"Tệp ZIP vượt quá {MAX_ARCHIVE_MIB} MiB.")
                destination = root / name
                destination.write_bytes(content)
                paths.append(destination)
            name = patch_name
            patch_path = root.parent / "upload.diff"
            patch_path.write_bytes(diff)
            _, result = check_patch(patch_path, paths, root)
            result["patch"] = patch_name
            for error in result["errors"]:
                path = error["path"]
                error["path"] = patch_name if path == str(patch_path) else path.removeprefix(str(root) + os.sep)
                error["message"] = error["message"].replace(str(patch_path), patch_name).replace(str(root) + os.sep, "")
    except (OSError, ValueError) as exc:
        result["errors"].append({"path": name, "message": str(exc), "stage": "input"})
    return result
