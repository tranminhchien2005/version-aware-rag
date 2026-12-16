"""Single-use P1.4 study. Use the reviewed 48 and isolated stdlib corpus."""
import os
import random
import shutil
import subprocess
from time import perf_counter
from zipfile import ZipFile, ZIP_DEFLATED

import torch
from scripts.build.prepare_p14 import historical_splits
from scripts.evaluate.cli import fingerprint
from src.core.common import source_path
from src.core.common import (ROOT, STDLIB_ROOT as LIB, append_jsonl, digest, file_hash, load_config,
                        load_environment, read_json, read_jsonl, utc_now, write_json)
from src.core.evaluation import validate_dataset
from src.core.runtime import make_pipeline, make_retriever

DATA = ROOT / "data/benchmarks/p14_48_20261215"
OUT = ROOT / "results/experiments/runs/p14_20261215"


def state():
    info = fingerprint(ROOT)
    paths = ["config.json", "snapshot.json", "data/corpus/manifest.json", "data/corpus/parents.jsonl", "data/corpus/chunks.jsonl",
             "data/corpus/index/meta.json", "data/corpus/index/vectors.npy", "data/corpus/index/api_symbols.json"]
    paths.extend(source_path(p["local_path"]) for p in read_json(LIB / "data/corpus/manifest.json"))
    info["files"].update({(LIB / p).relative_to(ROOT).as_posix(): file_hash(LIB / p) for p in paths})
    for path in historical_splits():
        info["files"][path.relative_to(ROOT).as_posix()] = file_hash(path)
    for name in ("checked_splits.json", "approved/questions.jsonl", "review/question_reviews.jsonl", "audit.json"):
        info["files"][(DATA / name).relative_to(ROOT).as_posix()] = file_hash(DATA / name)
    return info


def main():
    load_environment()
    torch.set_num_threads(4)
    info = state()
    if not os.environ.get("GEMINI_API_KEY") or info["model_id"] != "gemini-3.5-flash-lite":
        raise ValueError("Check model and key")
    config = load_config(LIB)
    qfile = DATA / "approved/questions.jsonl"
    questions = read_jsonl(qfile)
    assert len(questions) == 48 and all(q["review_sha256"] == read_json(DATA / "audit.json")["review_sha256"]
                                        for q in questions)
    OUT.mkdir(parents=True)
    shutil.copyfile(qfile, OUT / "questions.jsonl")
    with ZipFile(OUT / "source.zip", "x", ZIP_DEFLATED) as z:
        for path in info["files"]:
            if path.endswith(".py") or path.endswith("config.json") or path.startswith("requirements"):
                z.write(ROOT / path, path)
    snapshot = dict(created_at=utc_now(), state=info, fingerprint=digest(info), seed=2026, repeats=1,
                    split="test", questions_sha256=file_hash(qfile), source_sha256=file_hash(OUT / "source.zip"),
                    base_commit=subprocess.check_output(["git","rev-parse","HEAD"], text=True).strip(),
                    corpus=read_json(LIB / "snapshot.json")["corpus_version"], config=config)
    snapshot["snapshot_id"] = digest(snapshot)
    write_json(OUT / "freeze.json", snapshot)
    print("Frozen", snapshot["snapshot_id"], flush=True)
    rt = make_retriever(config, root=LIB)
    assert rt.corpus_version == snapshot["corpus"]
    validate_dataset(questions, chunks_by_id={c["chunk_id"]: c for c in rt.chunks})
    rt.embedder.encode(["warm up"])
    for q in questions:
        row = dict(question_id=q["question_id"], modes={})
        for mode in "AB":
            started = perf_counter()
            evidence = rt.search(q["question"], q["requested_versions"], mode)
            ids = [c["chunk_id"] for c in evidence]
            hit = any(set(s).issubset(ids) for s in q["acceptable_evidence_sets"])
            row["modes"][mode] = dict(ids=ids, complete=hit, ms=(perf_counter()-started)*1000)
        append_jsonl(OUT / "offline.jsonl", row)
    print("Offline complete", flush=True)
    assert state() == info and file_hash(OUT / "questions.jsonl") == snapshot["questions_sha256"]
    pipeline = make_pipeline(root=LIB, config=config, retriever_factory=lambda: rt, log_path=OUT / "trace.jsonl")
    rng = random.Random(snapshot["seed"])
    rng.shuffle(questions)
    write_json(OUT / "RUN_STARTED.json", dict(started=utc_now()))
    try:
        for i,q in enumerate(questions, 1):
            records = pipeline.run_paired(q["question"], q["requested_versions"], q["question_id"], rng.choice(["AB","BA"]))
            for r in records:
                r.update(repetition=1, freeze_fingerprint=snapshot["fingerprint"], snapshot_id=snapshot["snapshot_id"])
                append_jsonl(OUT / "runs.jsonl", r)
            print(i, [r["status"] for r in records], flush=True)
    finally:
        pipeline.close()
    write_json(OUT / "RUN_FINISHED.json", dict(finished=utc_now(), completed_question_runs=i))


if __name__ == "__main__":
    main()
