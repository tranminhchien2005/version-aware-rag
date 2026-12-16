"""Isolated standard-library corpus for three Python versions."""
import re
import shutil
from collections import Counter
from zipfile import ZipFile

from src.retrieval.chunk import build_chunks
from src.retrieval.collect import inspect_html
from src.core.common import source_path
from src.core.common import (ROOT, STDLIB_ROOT, PILOT_ROOT, PILOT_VERSIONS, DataError, digest, file_hash,
                        load_config, read_json, read_jsonl, utc_now, write_json, write_jsonl)
from src.retrieval.embedding import SentenceEmbedder

ARCHIVE = "https://docs.python.org/3.12/archives/python-3.12-docs-html.zip"
ARCHIVE_HASH = "a39d9c92bfdbb150aa0acd523c69d1adafe629395b9d322cbb6584b7fac6cc7b"
NEW = STDLIB_ROOT / "py312"


def collect_archive():
    path = STDLIB_ROOT / "stdlib.zip"
    if not path.exists():
        import requests
        response = requests.get(ARCHIVE, timeout=(10, 120))
        response.raise_for_status()
        if digest(response.content) != ARCHIVE_HASH:
            raise DataError("Bản ZIP khác snapshot đã chọn. Kiểm tra phiên bản trước khi cập nhật.")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(response.content)
    if file_hash(path) != ARCHIVE_HASH:
        raise DataError("Sai SHA-256 của kho Python 3.12.")
    pages = []
    (NEW / "data/sources/raw").mkdir(parents=True, exist_ok=True)
    with ZipFile(path) as archive:
        for member in sorted(archive.namelist()):
            match = re.fullmatch(r"python-3\.12-docs-html/library/([\w.-]+)\.html", member)
            if not match:
                continue
            module = match[1]
            url = f"https://docs.python.org/3.12/library/{module}.html"
            content = archive.read(member)
            title = inspect_html(content, "3.12")
            sha = digest(content)
            source = "py312_" + digest(url)[:16]
            local = f"data/sources/raw/{source}_{sha[:12]}.html"
            (NEW / local).write_bytes(content)
            pages.append(dict(module=module, source_id=source, source_version="3.12", url=url,
                              final_url=url, title=title, retrieved_at=utc_now(), sha256=sha,
                              archive_url=ARCHIVE, archive_sha256=ARCHIVE_HASH,
                              archive_member=member, local_path=local))
    if len({p["url"] for p in pages}) != 320 or len(pages) != 320:
        raise DataError("Danh mục HTML Python 3.12 không đủ 320 trang.")
    write_json(NEW / "data/corpus/manifest.json", pages)
    write_json(NEW / "data/corpus/history_reviews.json", [])
    return pages


def prepare():
    import torch
    torch.set_num_threads(4)
    pages = collect_archive()
    print("pages", len(pages), flush=True)
    config = dict(load_config(), supported_versions=list(PILOT_VERSIONS), pilot_312=True, stdlib_312=True)
    write_json(STDLIB_ROOT / "config.json", config)
    model = SentenceEmbedder(config)
    chunks = build_chunks(NEW, model, config, progress=lambda n, total, count:
                          print(n, total, count, flush=True) if n % 30 == 0 else None)
    print("chunks", len(chunks), flush=True)
    return model


def assemble(model):
    import numpy as np
    from src.retrieval.symbols import build_symbol_map
    from src.retrieval.retrieve import validate_index_data
    data = STDLIB_ROOT / "data/corpus"
    index = data / "index"
    index.mkdir(parents=True, exist_ok=True)
    (STDLIB_ROOT / "data/sources/raw").mkdir(parents=True, exist_ok=True)
    pages, parents, chunks = [], [], []
    for base in (ROOT, NEW):
        manifest = [p for p in read_json(base / "data/corpus/manifest.json") if "/library/" in p["url"]]
        ids = {p["source_id"] for p in manifest}
        for page in manifest:
            source = base / source_path(page["local_path"])
            if file_hash(source) != page["sha256"]:
                raise DataError(f"HTML đã đổi: {source}")
            shutil.copyfile(source, STDLIB_ROOT / source_path(page["local_path"]))
        pages.extend(manifest)
        parents.extend(p for p in read_jsonl(base / "data/corpus/parents.jsonl") if p["source_id"] in ids)
        chunks.extend(c for c in read_jsonl(base / "data/corpus/chunks.jsonl") if c["source_id"] in ids)
    missing = {p["source_id"] for p in pages} - {c["source_id"] for c in chunks}
    if missing:
        raise DataError(f"Không có đoạn trên trang: {missing}")
    write_json(data / "manifest.json", pages)
    write_jsonl(data / "parents.jsonl", parents)
    write_jsonl(data / "chunks.jsonl", chunks)
    print("merged", len(pages), len(chunks), flush=True)
    # Only reuse normalized vectors for identical text under the identical encoder.
    cache = {}
    for base in (ROOT, PILOT_ROOT):
        if not (base / "data/corpus/index/meta.json").exists():
            continue
        meta = read_json(base / "data/corpus/index/meta.json")
        vec = base / "data/corpus/index/vectors.npy"
        path = base / "data/corpus/chunks.jsonl"
        if (meta["embedding"] != model.identity or file_hash(path) != meta["chunks_sha256"]
                or file_hash(vec) != meta["vectors_sha256"]):
            raise DataError("Không thể tái sử dụng vector từ chỉ mục đã thay đổi.")
        vectors = np.load(vec, mmap_mode="r", allow_pickle=False)
        for row, cid, c in zip(vectors, meta["chunk_ids"], read_jsonl(path), strict=True):
            if c["chunk_id"] != cid:
                raise DataError("Sai thứ tự vector.")
            cache.setdefault(c["text"], row)
    missing_texts = list(dict.fromkeys(c["text"] for c in chunks if c["text"] not in cache))
    print("new embeddings", len(missing_texts), flush=True)
    missing_texts.sort(key=len)
    checkpoint = STDLIB_ROOT / "embeddings"
    checkpoint.mkdir(exist_ok=True)
    for start in range(0, len(missing_texts), 128):
        batch = missing_texts[start:start + 128]
        path = checkpoint / (digest([model.identity, batch]) + ".npy")
        if not path.exists():
            tmp = path.with_suffix(".tmp.npy")
            np.save(tmp, model.encode(batch), allow_pickle=False)
            tmp.replace(path)
        cache.update(zip(batch, np.load(path, allow_pickle=False), strict=True))
        if start % 512 == 0:
            print(start + len(batch), len(missing_texts), flush=True)
    matrix = np.asarray([cache[c["text"]] for c in chunks], dtype=np.float32)
    meta = dict(chunks_sha256=file_hash(data / "chunks.jsonl"), embedding=model.identity,
                chunk_ids=[c["chunk_id"] for c in chunks], shape=list(matrix.shape))
    validate_index_data(chunks, matrix, meta)
    np.save(index / "vectors.npy", matrix, allow_pickle=False)
    meta["vectors_sha256"] = file_hash(index / "vectors.npy")
    meta["corpus_version"] = digest(meta)
    write_json(index / "meta.json", meta)
    symbols = build_symbol_map(STDLIB_ROOT)
    snapshot = dict(corpus_version=digest(dict(base_corpus_version=meta["corpus_version"],
                                               symbol_map_version=symbols["map_version"])),
                    index_version=meta["corpus_version"], manifest_sha256=file_hash(data / "manifest.json"),
                    pages=len(pages), chunks=len(chunks), new_embeddings=len(missing_texts),
                    pages_by_version=Counter(p["source_version"] for p in pages),
                    versions=Counter(c["source_version"] for c in chunks),
                    aliases=len(symbols["entries"]))
    write_json(STDLIB_ROOT / "snapshot.json", snapshot)
    print(snapshot)


if __name__ == "__main__":
    assemble(prepare())
