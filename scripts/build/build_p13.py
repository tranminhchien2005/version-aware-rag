"""Build the isolated six-module index, never write into the default corpus."""
import shutil

from src.retrieval.chunk import build_chunks
from src.retrieval.collect import collect
from src.core.common import source_path
from src.core.common import (PILOT_MODULES, PILOT_ROOT, PILOT_VERSIONS, ROOT, file_hash, load_config,
                        read_json, write_json)
from src.retrieval.embedding import SentenceEmbedder
from src.retrieval.retrieve import build_index


def build():
    import torch
    torch.set_num_threads(4)
    root = PILOT_ROOT
    data = root / "data/corpus"
    data.mkdir(parents=True, exist_ok=True)
    manifest = data / "manifest.json"
    if not manifest.exists():
        old = [p for p in read_json(ROOT / "data/corpus/manifest.json") if p["module"] in PILOT_MODULES]
        for p in old:
            dest = root / source_path(p["local_path"])
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / source_path(p["local_path"]), dest)
        write_json(manifest, old)
    specs = [dict(source_id="py312_" + m, source_version="3.12", module=m,
                  url=f"https://docs.python.org/3.12/library/{m}.html") for m in PILOT_MODULES]
    pages = collect(specs, root, versions=PILOT_VERSIONS)
    expected = {(v, m) for v in PILOT_VERSIONS for m in PILOT_MODULES if (v, m) != ("3.10", "tomllib")}
    assert len(pages) == len(expected) and {(p["source_version"], p["module"]) for p in pages} == expected
    assert all(file_hash(root / source_path(p["local_path"])) == p["sha256"] for p in pages)
    print(len(pages), "pages", flush=True)
    config = dict(load_config(), supported_versions=list(PILOT_VERSIONS), pilot_312=True)
    write_json(root / "config.json", config)
    write_json(data / "history_reviews.json", [])
    model = SentenceEmbedder(config)
    chunks = build_chunks(root, model, config)
    print(len(chunks), "chunks", flush=True)
    meta = build_index(root, model, batch_size=48, progress=lambda n, total: print(n, total, flush=True))
    write_json(root / "snapshot.json", dict(corpus_version=meta["corpus_version"],
               manifest_sha256=file_hash(manifest), pages=len(pages), chunks=len(chunks),
               versions={v: sum(c["source_version"] == v for c in chunks) for v in PILOT_VERSIONS}))


if __name__ == "__main__":
    build()
