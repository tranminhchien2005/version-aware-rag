"""Read Python inputs in ZIP archives without writing their contents to disk."""
from collections import Counter
from dataclasses import dataclass
from functools import partial
from io import BytesIO, TextIOWrapper
import lzma
from pathlib import PurePosixPath
import stat
import tokenize
from zipfile import BadZipFile, ZipFile
import zlib

from .compatibility_patch import PATCH_RULES, preview_encoded_patch
from .compatibility_report import CompatibilityReport, EXCLUDED_DIRECTORIES


MAX_ARCHIVE_MIB = 16
MAX_ARCHIVE_BYTES = MAX_ARCHIVE_MIB * 1024**2
MAX_ARCHIVE_ENTRIES = 10_000
MAX_SOURCE_BYTES = 1024**2
MAX_SOURCE_FILES = 200
MAX_TOTAL_SOURCE_BYTES = 20 * 1024**2
_ARCHIVE_ERRORS = (BadZipFile, OSError, EOFError, RuntimeError, UnicodeError, lzma.LZMAError, zlib.error)
_EXCLUDED_ARCHIVE_DIRECTORIES = EXCLUDED_DIRECTORIES | {"__macosx"}


@dataclass
class ScanBudget:
    files_left: int = MAX_SOURCE_FILES
    bytes_left: int = MAX_TOTAL_SOURCE_BYTES

    def reserve(self, size):
        self.files_left -= 1
        if size > MAX_SOURCE_BYTES:
            return "Tệp Python vượt quá 1 MiB."
        if size > self.bytes_left:
            return "Tổng dung lượng mã Python vượt quá 20 MiB."
        self.bytes_left -= size


@dataclass(frozen=True)
class ArchivePatchPreview:
    diff: bytes
    display_diff: str
    files_changed: int
    before_count: int
    after_count: int


def decode_python_source(content):
    stream = BytesIO(content)
    encoding, _ = tokenize.detect_encoding(stream.readline)
    stream.seek(0)
    with TextIOWrapper(stream, encoding=encoding) as source:
        return source.read()


def _source_entries(archive, name, report):
    seen = set()
    for entry in sorted(archive.infolist(), key=lambda item: item.filename):
        path = PurePosixPath(entry.filename.replace("\\", "/"))
        if entry.is_dir() or path.suffix.lower() != ".py":
            continue
        display_path = f"{name}!/{path.as_posix()}"
        if path.is_absolute() or ".." in path.parts or ":" in path.parts[0]:
            report.error(display_path, "Đường dẫn tệp trong ZIP không hợp lệ.")
            continue
        if any(part.lower() in _EXCLUDED_ARCHIVE_DIRECTORIES for part in path.parts[:-1]):
            continue
        if stat.S_ISLNK(entry.external_attr >> 16):
            continue
        if path in seen:
            report.error(display_path, "Đường dẫn tệp bị trùng trong ZIP.")
            continue
        seen.add(path)
        yield entry, display_path


def scan_archive(report, name, stream, size, *, budget=None, sources=None, members=None):
    if size > MAX_ARCHIVE_BYTES:
        report.error(name, f"Tệp ZIP vượt quá {MAX_ARCHIVE_MIB} MiB.")
        return
    budget = ScanBudget() if budget is None else budget
    try:
        with ZipFile(stream) as archive:
            if len(archive.infolist()) > MAX_ARCHIVE_ENTRIES:
                report.error(name, f"Tệp ZIP có quá {MAX_ARCHIVE_ENTRIES:,} mục.")
                return
            entries = _source_entries(archive, name, report)
            previous_errors = len(report.errors)
            found = False
            for entry, display_path in entries:
                found = True
                if not budget.files_left:
                    report.error(name, f"Đã đạt giới hạn {MAX_SOURCE_FILES} tệp Python.")
                    break
                if problem := budget.reserve(entry.file_size):
                    report.error(display_path, problem)
                    continue
                try:
                    with archive.open(entry) as member:
                        content = member.read(MAX_SOURCE_BYTES + 1)
                except _ARCHIVE_ERRORS as exc:
                    report.error(display_path, f"Không đọc được tệp trong ZIP. {exc}")
                    continue
                if len(content) != entry.file_size:
                    report.error(display_path, "Kích thước tệp trong ZIP không khớp.")
                    continue
                report.add_file(display_path, partial(_uploaded_source, display_path, content, sources))
                if members is not None:
                    members[display_path.removeprefix(name + "!/")] = content
            if not found and len(report.errors) == previous_errors:
                report.error(name, "Không tìm thấy tệp Python trong ZIP.")
    except _ARCHIVE_ERRORS as exc:
        report.error(name, f"Không đọc được tệp ZIP. {exc}")


def _uploaded_source(name, data, sources):
    source = decode_python_source(data)
    if sources is not None:
        sources[name] = source
    return source


def scan_uploads(uploads, target, *, baseline=None, sources=None, archive_members=None, archive_uploads=None):
    """Scan a batch of (original filename, bytes) inputs and keep partial results."""
    report = CompatibilityReport(target, baseline=baseline)
    budget = ScanBudget()
    names = Counter()
    used_names = set()
    for original_name, data in uploads:
        path = PurePosixPath(original_name.replace("\\", "/"))
        basename = path.name or original_name
        name = basename
        while name in used_names:
            names[basename] += 1
            name = f"{path.stem} ({names[basename] + 1}){path.suffix}"
        used_names.add(name)
        if not budget.files_left:
            report.error(name, f"Đã đạt giới hạn {MAX_SOURCE_FILES} tệp Python.")
            break
        if path.suffix.lower() == ".zip":
            members = archive_members.setdefault(name, {}) if archive_members is not None else None
            if archive_uploads is not None:
                archive_uploads[name] = data
            scan_archive(report, name, BytesIO(data), len(data), budget=budget, sources=sources, members=members)
        elif path.suffix.lower() != ".py":
            report.error(name, "Chỉ hỗ trợ tệp .py hoặc .zip.")
        elif problem := budget.reserve(len(data)):
            report.error(name, problem)
        else:
            report.add_file(name, partial(_uploaded_source, name, data, sources))
    return report.to_dict()


def preview_archive_patch(name, members, files, errors, target, *, selected=None, decisions=None):
    """Bundle verified hunks for one archive, using its unpacked member paths."""
    return preview_source_bundle(members, files, errors, target, archive_name=name, selected=selected,
                                 decisions=decisions)


def preview_source_bundle(members, files, errors, target, *, archive_name=None, selected=None, decisions=None):
    """Build a diff from original Python file bytes and a selection of findings."""
    if target != "3.12":
        return None
    duplicates = Counter(path.casefold() for path in members)
    invalid = {row["path"] for row in errors}
    diffs, display = [], []
    before = after = 0
    for path, original in sorted(members.items()):
        display_path = f"{archive_name}!/{path}" if archive_name else path
        findings = files.get(display_path, ())
        before += len(findings)
        after += len(findings)
        choices = selected.get(display_path, ()) if selected is not None else None
        file_decisions = decisions.get(display_path) if decisions is not None else None
        if (choices is not None and not choices) or not any(finding["rule_id"] in PATCH_RULES for finding in findings):
            continue
        if display_path in invalid or duplicates[path.casefold()] > 1:
            if file_decisions is not None:
                reason = "archiveMemberConflict" if archive_name else "unsupportedPath"
                file_decisions.update(dict.fromkeys(file_decisions, reason))
            continue
        result = preview_encoded_patch(original, path, target, selected=choices, filename=display_path,
                                       decisions=file_decisions)
        if result is None:
            continue
        patch, diff = result
        diffs.append(diff)
        display.append(patch.diff)
        after -= patch.before_count - patch.after_count
    if not diffs:
        return None
    return ArchivePatchPreview(diff=b"".join(diffs), display_diff="".join(display), files_changed=len(diffs),
                               before_count=before, after_count=after)
