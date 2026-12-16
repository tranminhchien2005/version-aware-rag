"""Check local provenance and index alignment without loading the language model."""
from collections import Counter
from zipfile import ZipFile

import numpy as np

from scripts.build.build_stdlib import ARCHIVE_HASH
from src.core.common import source_path
from src.core.common import (ROOT, STDLIB_ROOT, DataError, digest, file_hash, read_json,
                        read_jsonl, write_json)
from src.core.version_policy import validate_chunk


def require(ok, detail):
    if not ok:
        raise DataError(f"Sai dữ liệu kho thư viện chuẩn tại {detail}")


def audit():
    data = STDLIB_ROOT / "data/corpus"
    archive = STDLIB_ROOT / "stdlib.zip"
    require(file_hash(archive) == ARCHIVE_HASH, archive)
    pages = read_json(data / "manifest.json")
    by_id = {p["source_id"]: p for p in pages}
    require(len(by_id) == len(pages) == len({p["url"] for p in pages}) == 950, "manifest")
    with ZipFile(archive) as z:
        for p in pages:
            require(file_hash(STDLIB_ROOT / source_path(p["local_path"])) == p["sha256"], p["url"])
            if p["source_version"] == "3.12":
                member = "python-3.12-docs-html/library/" + p["module"] + ".html"
                require(member == p["archive_member"] and digest(z.read(member)) == p["sha256"], member)
            else:
                require(file_hash(ROOT / source_path(p["local_path"])) == p["sha256"], p["url"])
    meta = read_json(data / "index/meta.json")
    vec = data / "index/vectors.npy"
    require(file_hash(vec) == meta["vectors_sha256"], vec)
    shape = list(np.load(vec, mmap_mode="r", allow_pickle=False).shape)
    require(shape == meta["shape"] and shape[0] == len(set(meta["chunk_ids"])) == 91280, shape)
    require(file_hash(data / "chunks.jsonl") == meta["chunks_sha256"], "chunks")
    parents = {p["parent_id"]: p for p in read_jsonl(data / "parents.jsonl")}
    counts = Counter()
    for cid, c in zip(meta["chunk_ids"], read_jsonl(data / "chunks.jsonl"), strict=True):
        validate_chunk(c)
        p = by_id[c["source_id"]]
        require(cid == c["chunk_id"] and c["source_sha256"] == p["sha256"]
                and c["url"].split("#")[0] == p["url"]
                and all(c[k] == p[k] for k in ("module", "source_version")), cid)
        parent = parents[c["parent_id"]]
        require(parent["source_id"] == c["source_id"] and parent["url"] == c["url"], cid)
        if cid.startswith("ch_"):
            start, end = c["parent_start"], c["parent_end"]
            require(0 <= start < end <= len(parent["text"])
                    and c["text"].endswith(parent["text"][start:end]), cid)
        counts[c["source_id"]] += 1
    require(set(counts) == set(by_id), "coverage")
    baseline = read_json(ROOT / "data/benchmarks/p1_sparse_transfer_20261215/freeze.json")["sha256"]
    original = ["config.json", "data/corpus/chunks.jsonl", "data/corpus/index/meta.json", "data/corpus/index/vectors.npy"]
    for name in original:
        require(file_hash(ROOT / name) == baseline[name.replace("data/corpus/", "data/")], name)
    new = sorted((p for p in pages if p["source_version"] == "3.12"), key=lambda p: p["module"])
    require(len(new) == 320, "3.12")
    lines = ["# Thư viện chuẩn Python 3.12", "", "| Trang | Số đoạn |", "| --- | ---: |"]
    lines.extend(f"| [{p['module']}]({p['url']}) | {counts[p['source_id']]} |" for p in new)
    (STDLIB_ROOT / "pages_312.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    report = dict(index=meta["corpus_version"], archive_sha256=ARCHIVE_HASH, pages=len(counts),
                  chunks=sum(counts.values()), shape=shape, original_verified=original)
    write_json(STDLIB_ROOT / "audit.json", report)
    print(report)


if __name__ == "__main__":
    audit()
