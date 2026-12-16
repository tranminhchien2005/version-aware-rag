"""Build a separate corpus from official HTML archives, then activate it."""
import argparse
from pathlib import Path, PurePosixPath
import shutil
from tempfile import TemporaryDirectory
import time
from zipfile import ZipFile

from filelock import FileLock
import numpy as np

from scripts.audit.paths import relocated
from src.core.common import source_path
from src.core.common import ROOT, DataError, digest, file_hash, load_config, read_json, read_jsonl, utc_now, write_json
from src.retrieval.collect import inspect_html
from src.retrieval.retrieve import validate_index_data
from src.retrieval.symbols import MAP_PATH, build_symbol_map, load_symbol_map

ARCHIVES = {
    "3.10": "https://docs.python.org/3.10/archives/python-3.10.22-docs-html.zip",
    "3.11": "https://docs.python.org/3.11/archives/python-3.11.18-docs-html.zip",
}
SECTIONS = {"library", "reference", "tutorial", "howto", "using", "faq", "c-api", "extending", "installing", "distributing", "distutils"}
ARTIFACTS = ("manifest.json", "chunks.jsonl", "parents.jsonl", "history_candidates.jsonl", "chunk_meta.json", "history_reviews.json", "index/meta.json", "index/vectors.npy")


def log(stage, **data):
    print(dict(stage=stage, **data), flush=True)


def snapshot_baseline(target):
    if (target / "baseline.json").exists():
        metadata = read_json(target / "baseline.json")
        metadata["files"] = {relocated(k): v for k, v in metadata["files"].items()}
        if any(file_hash(target / path) != value for path, value in metadata["files"].items()):
            raise DataError("Snapshot gốc đã thay đổi")
        return
    target.mkdir(parents=True, exist_ok=True)
    files = ["data/corpus/" + name for name in ARTIFACTS] + ["data/benchmarks/dev.jsonl", "data/benchmarks/test.jsonl", "data/sources/sources.json"]
    if (ROOT / MAP_PATH).is_file():
        files.append(MAP_PATH)
    files.extend(source_path(item["local_path"]) for item in read_json(ROOT / "data/corpus/manifest.json"))
    files.append("config.json")
    for relative in files:
        destination = target / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / relative, destination)
    write_json(target / "baseline.json", {"created_at": utc_now(), "files": {p: file_hash(target / p) for p in files}})


def archive_page(member):
    path = PurePosixPath(member)
    if path.is_absolute() or ".." in path.parts:
        raise DataError("Đường dẫn không an toàn trong archive")
    parts = path.parts
    if parts and parts[0].startswith("python-"):
        parts = parts[1:]
    path = PurePosixPath(*parts)
    if path.suffix != ".html":
        return None
    if len(parts) > 1 and parts[0] in SECTIONS:
        return path.as_posix()
    if path.as_posix() == "glossary.html":
        return path.as_posix()
    return None


def download_archives(target):
    import requests
    folder = target / "archives"
    folder.mkdir(parents=True, exist_ok=True)
    for version, url in ARCHIVES.items():
        path = folder / url.rsplit("/", 1)[-1]
        if not path.exists():
            temporary = path.with_suffix(".tmp")
            with requests.get(url, stream=True, timeout=(10, 120)) as response:
                response.raise_for_status()
                if response.url != url:
                    raise DataError("Archive đã chuyển hướng; kiểm tra nguồn trước khi tải lại")
                with temporary.open("wb") as output:
                    for block in response.iter_content(1024 * 1024):
                        output.write(block)
            with ZipFile(temporary) as archive:
                if archive.testzip() is not None:
                    raise DataError("Archive hỏng")
            temporary.replace(path)
        log("archive", version=version, bytes=path.stat().st_size, sha256=file_hash(path))


def import_archives(target, baseline):
    manifest = read_json(baseline / "data/corpus/manifest.json")
    preserved = {r["url"] for r in manifest}
    for item in manifest:
        destination = target / source_path(item["local_path"])
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(baseline / source_path(item["local_path"]), destination)
    excluded, archive_info = [], []
    for version, url in ARCHIVES.items():
        path = target / "archives" / url.rsplit("/", 1)[-1]
        sha = file_hash(path)
        count = 0
        with ZipFile(path) as archive:
            for name in sorted(archive.namelist()):
                relative = archive_page(name)
                if relative is None:
                    continue
                page_url = f"https://docs.python.org/{version}/{relative}"
                if page_url in preserved:
                    continue
                content = archive.read(name)
                try:
                    title = inspect_html(content, version)
                except DataError as exc:
                    excluded.append({"version": version, "member": name, "reason": str(exc)})
                    continue
                module = PurePosixPath(relative).stem
                category = relative.split("/")[0]
                if module in ("functions", "stdtypes", "exceptions", "constants") and category == "library":
                    module = "builtins"
                elif category != "library":
                    module = category.replace(".html", "") + "." + module
                source_id = "py" + version.replace(".", "") + "_" + digest(relative)[:16]
                local = "data/sources/raw/" + source_id + "_" + digest(content)[:12] + ".html"
                (target / local).parent.mkdir(parents=True, exist_ok=True)
                (target / local).write_bytes(content)
                manifest.append({"source_id": source_id, "source_version": version, "module": module,
                                 "url": page_url, "final_url": page_url, "title": title, "retrieved_at": utc_now(),
                                 "sha256": digest(content), "local_path": local, "archive_url": url,
                                 "archive_sha256": sha, "archive_member": name})
                count += 1
        archive_info.append({"version": version, "url": url, "sha256": sha, "pages_imported": count})
        log("imported", version=version, pages=count)
    # Current-version release notes only; older release histories/navigation
    # are not mixed into the current API corpus.
    for version, url in ARCHIVES.items():
        path = target / "archives" / url.rsplit("/", 1)[-1]
        with ZipFile(path) as archive:
            matches = [n for n in archive.namelist() if n.endswith(f"/whatsnew/{version}.html") or n == f"whatsnew/{version}.html"]
            for name in matches:
                content = archive.read(name)
                source_id = "py" + version.replace(".", "") + "_whatsnew"
                local = f"data/sources/raw/{source_id}_{digest(content)[:12]}.html"
                (target / local).write_bytes(content)
                page_url = f"https://docs.python.org/{version}/whatsnew/{version}.html"
                manifest.append({"source_id": source_id, "source_version": version, "module": "whatsnew",
                                 "url": page_url, "final_url": page_url, "title": inspect_html(content, version),
                                 "retrieved_at": utc_now(), "sha256": digest(content), "local_path": local,
                                 "archive_url": url, "archive_sha256": file_hash(path), "archive_member": name})
    manifest.sort(key=lambda r: r["source_id"])
    if len({r["url"] for r in manifest}) != len(manifest):
        raise DataError("Trùng URL nguồn")
    write_json(target / "data/corpus/manifest.json", manifest)
    write_json(target / "data/corpus/history_reviews.json", [])
    shutil.copy2(ROOT / "config.json", target / "config.json")
    write_json(target / "import.json", {"created_at": utc_now(), "archives": archive_info,
                                         "pages": len(manifest), "preserved_baseline_pages": len(preserved), "excluded": excluded})
    return manifest


def build(target, baseline):
    from src.retrieval.chunk import build_chunks
    from src.retrieval.embedding import SentenceEmbedder
    from src.retrieval.retrieve import build_index
    target.mkdir(parents=True, exist_ok=True)
    snapshot_baseline(baseline)
    if not (target / "frozen_before.json").exists():
        paths = sorted(p for p in (ROOT / "results/experiments/frozen").rglob("*") if p.is_file())
        write_json(target / "frozen_before.json", {"files": {p.relative_to(ROOT).as_posix(): file_hash(p) for p in paths}})
    pages = import_archives(target, baseline)
    config = load_config(ROOT)
    embedder = SentenceEmbedder(config)
    chunks = build_chunks(target, embedder, config,
                          progress=lambda n, total, count: log("chunking", page=n, total=total, chunks=count) if n % 25 == 0 or n == total else None)
    old = {r["chunk_id"]: r for r in read_jsonl(baseline / "data/corpus/chunks.jsonl")}
    current = {r["chunk_id"]: r for r in chunks}
    if any(current.get(key) != value for key, value in old.items()):
        raise DataError("Các chunk gốc đã thay đổi; chưa kích hoạt corpus mới")
    meta = build_index(target, embedder, progress=lambda n, total: log("embedding", done=n, total=total))
    build_symbol_map(target)
    files = ["data/corpus/" + name for name in ARTIFACTS] + [MAP_PATH]
    write_json(target / "ready.json", {"created_at": utc_now(), "pages": len(pages), "chunks": len(chunks),
                                       "preserved_baseline_chunks": len(old), "corpus_version": meta["corpus_version"],
                                       "files": {p: file_hash(target / p) for p in files}})
    log("ready", pages=len(pages), chunks=len(chunks), shape=meta["shape"])


def activate(target, baseline):
    (ROOT / "data/corpus/corpora").mkdir(parents=True, exist_ok=True)
    with FileLock(ROOT / "data/corpus/corpora/activation.lock"):
        _activate(target, baseline)


def _activate(target, baseline):
    metadata = read_json(target / "ready.json") if (target / "ready.json").exists() else read_json(target / "baseline.json")
    metadata["files"] = {relocated(k): v for k, v in metadata["files"].items()}
    if not {"data/corpus/" + p for p in ARTIFACTS} <= set(metadata["files"]):
        raise DataError("Snapshot chưa có đủ thành phần corpus/chỉ mục")
    if any(not (target / p).is_file() or file_hash(target / p) != value for p, value in metadata["files"].items()):
        raise DataError("Snapshot không khớp hash; không kích hoạt")
    snapshot_baseline(baseline)
    manifest = read_json(target / "data/corpus/manifest.json")
    for item in manifest:
        if file_hash(target / source_path(item["local_path"])) != item["sha256"]:
            raise DataError("HTML snapshot không khớp manifest")
        destination = ROOT / source_path(item["local_path"])
        if destination.exists() and file_hash(destination) != item["sha256"]:
            raise DataError("HTML đang có khác nội dung snapshot: " + item["local_path"])
    index = read_json(target / "data/corpus/index/meta.json")
    if index["corpus_version"] != digest({k: v for k, v in index.items() if k != "corpus_version"}):
        raise DataError("Metadata chỉ mục không nhất quán")
    for path, key in (("data/corpus/chunks.jsonl", "chunks_sha256"), ("data/corpus/index/vectors.npy", "vectors_sha256")):
        if metadata["files"][path] != index[key]:
            raise DataError("Snapshot không khớp chỉ mục: " + path)
    chunks = read_jsonl(target / "data/corpus/chunks.jsonl")
    validate_index_data(chunks, np.load(target / "data/corpus/index/vectors.npy", mmap_mode="r", allow_pickle=False), index)
    if MAP_PATH in metadata["files"]:
        load_symbol_map(target, chunks, index)
    del chunks
    rollback = ROOT / "data/corpus/corpora" / ("activation_backup_" + str(time.time_ns()))
    paths = [MAP_PATH] + ["data/corpus/" + name for name in ARTIFACTS]
    with TemporaryDirectory(dir=ROOT / "data/corpus/corpora") as temporary:
        staged = Path(temporary)
        for path in paths:
            if path != MAP_PATH or (ROOT / path).is_file():
                backup = rollback / Path(path).relative_to("data")
                backup.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(ROOT / path, backup)
            if path in metadata["files"]:
                (staged / path).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(target / path, staged / path)
                if file_hash(staged / path) != metadata["files"][path]:
                    raise DataError("Bản sao kích hoạt không khớp snapshot: " + path)
        for item in manifest:
            destination = ROOT / source_path(item["local_path"])
            if not destination.exists():
                destination.parent.mkdir(parents=True, exist_ok=True)
                pending = staged / "page.tmp"
                shutil.copy2(target / source_path(item["local_path"]), pending)
                if file_hash(pending) != item["sha256"]:
                    raise DataError("Bản sao HTML không khớp manifest")
                pending.replace(destination)
        changed = []
        try:
            for path in paths:
                if path in metadata["files"]:
                    (staged / path).replace(ROOT / path)
                elif (ROOT / path).exists():
                    (ROOT / path).unlink()
                else:
                    continue
                changed.append(path)
        except BaseException:
            for path in reversed(changed):
                backup = rollback / Path(path).relative_to("data")
                if backup.is_file():
                    shutil.copy2(backup, ROOT / path)
                else:
                    (ROOT / path).unlink()
            raise
    log("activated", snapshot=str(target), pages=len(manifest))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("download", "build", "activate"))
    parser.add_argument("--snapshot", type=Path, default=ROOT / "data/corpus/corpora/full_20261126")
    parser.add_argument("--baseline", type=Path, default=ROOT / "data/corpus/corpora/baseline_20261126")
    args = parser.parse_args()
    {"download": lambda: download_archives(args.snapshot), "build": lambda: build(args.snapshot, args.baseline),
     "activate": lambda: activate(args.snapshot, args.baseline)}[args.action]()


if __name__ == "__main__":
    main()
