"""Single-use P1.4 study. Use the reviewed 48 and isolated stdlib corpus."""
import argparse
import os
import random
import subprocess
from time import perf_counter
from zipfile import ZipFile, ZIP_DEFLATED

from scripts.audit.gold_review import approved_questions, load_review
from scripts.build.prepare_p14 import DRAFT as DATA, check_split, historical_splits
from scripts.evaluate.cli import fingerprint
from src.core.common import (ROOT, STDLIB_ROOT as LIB, DataError, append_jsonl, digest, file_hash, load_config,
                        load_environment, parse_jsonl, read_json, read_jsonl, source_path, utc_now, write_json)
from src.core.evaluation import validate_dataset
from src.core.runtime import make_pipeline, make_retriever

# questions_sha256 from the original P1.4 freeze, independent of the mutable input files.
APPROVED_SHA256 = "ba2b6bc3275d6a0a0e39de6f1c1a25db7d27750a3d595bb583ee598e5e555453"
OUT = ROOT / "results/experiments/runs/p14_20261215"


def git_commit(root):
    """Never attribute an extracted ZIP to an unrelated parent repository."""
    if not (root / ".git").exists():
        return None
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root,
                                       stderr=subprocess.PIPE, text=True).strip()
    except (OSError, subprocess.CalledProcessError) as exc:
        raise DataError("Không đọc được commit của kho Git hiện tại.") from exc


def read_approved(path):
    content = path.read_bytes()
    if digest(content) != APPROVED_SHA256:
        raise DataError("SHA-256 bộ câu hỏi P1.4 khác bản đã duyệt ngày 15/12/2026.")
    return content, parse_jsonl(content.decode("utf-8-sig"), path)


def verify_inputs():
    content, questions = read_approved(DATA / "approved/questions.jsonl")
    audit = read_json(DATA / "audit.json")
    draft = DATA / "questions.jsonl"
    if file_hash(draft) != audit["questions_sha256"]:
        raise DataError("Bản nháp P1.4 đã thay đổi.")
    rows, opposite, chunks, _, identity = load_review(LIB, draft, "test")
    if identity != audit["review_sha256"]:
        raise DataError("Bằng chứng P1.4 khác bản đã duyệt.")
    reviews = read_jsonl(DATA / "review/question_reviews.jsonl")
    if len(questions) != 48 or questions != approved_questions(rows, reviews, identity):
        raise DataError("Nội dung P1.4 khác câu hỏi hoặc phiếu duyệt gốc.")
    families = {q["subject"].split(".")[0] for q in questions}
    if len(families) != 48 or check_split(chunks, families) != audit["checked_splits"]:
        raise DataError("Danh sách đối chiếu P1.4 không khớp.")
    validate_dataset(questions, opposite, chunks_by_id=chunks)
    return content, questions


def state():
    info = fingerprint(ROOT)
    paths = ["config.json", "snapshot.json", "data/corpus/manifest.json", "data/corpus/parents.jsonl", "data/corpus/chunks.jsonl",
             "data/corpus/index/meta.json", "data/corpus/index/vectors.npy", "data/corpus/index/api_symbols.json"]
    paths.extend(source_path(p["local_path"]) for p in read_json(LIB / "data/corpus/manifest.json"))
    info["files"].update({(LIB / p).relative_to(ROOT).as_posix(): file_hash(LIB / p) for p in paths})
    for path in historical_splits():
        info["files"][path.relative_to(ROOT).as_posix()] = file_hash(path)
    for name in ("checked_splits.json", "questions.jsonl", "approved/questions.jsonl", "review/question_reviews.jsonl", "audit.json"):
        info["files"][(DATA / name).relative_to(ROOT).as_posix()] = file_hash(DATA / name)
    return info


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-only", action="store_true", help="Kiểm tra hồ sơ P1.4 ngoại tuyến rồi dừng.")
    args = parser.parse_args(argv)
    if not args.check_only and OUT.exists():
        raise DataError(f"Đã có kết quả tại {OUT}. Dùng --check-only để kiểm tra dữ liệu.")
    content, questions = verify_inputs()
    if args.check_only:
        print("P1.4 đạt kiểm tra 48 câu đã duyệt, 48 họ API và 27 tệp đối chiếu.")
        return

    import torch
    load_environment()
    torch.set_num_threads(4)
    info = state()
    if not os.environ.get("GEMINI_API_KEY") or info["model_id"] != "gemini-3.5-flash-lite":
        raise DataError("Kiểm tra GEMINI_API_KEY và LLM_MODEL.")
    config = load_config(LIB)
    commit = git_commit(ROOT)
    corpus = read_json(LIB / "snapshot.json")["corpus_version"]
    rt = make_retriever(config, root=LIB)
    if rt.corpus_version != corpus:
        raise DataError("Chỉ mục không khớp snapshot P1.4.")
    validate_dataset(questions, chunks_by_id={c["chunk_id"]: c for c in rt.chunks})
    rt.embedder.encode(["warm up"])
    OUT.mkdir(parents=True)
    (OUT / "questions.jsonl").write_bytes(content)
    with ZipFile(OUT / "source.zip", "x", ZIP_DEFLATED) as z:
        for path in info["files"]:
            if path.endswith(".py") or path.endswith("config.json") or path.startswith("requirements"):
                z.write(ROOT / path, path)
    snapshot = dict(created_at=utc_now(), state=info, fingerprint=digest(info), seed=2026, repeats=1,
                    split="test", questions_sha256=APPROVED_SHA256, source_sha256=file_hash(OUT / "source.zip"),
                    base_commit=commit,
                    corpus=corpus, config=config)
    snapshot["snapshot_id"] = digest(snapshot)
    write_json(OUT / "freeze.json", snapshot)
    print("Frozen", snapshot["snapshot_id"], flush=True)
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
    if state() != info or file_hash(OUT / "questions.jsonl") != APPROVED_SHA256:
        raise DataError("Đầu vào đã thay đổi sau khi đóng băng P1.4.")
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
