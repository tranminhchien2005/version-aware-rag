"""Owner-authorized history snapshot and paired exploratory version-difference runs."""
import argparse
from collections import Counter
import copy
from pathlib import Path
import random
import shutil

import numpy as np

from scripts.evaluate.cli import fingerprint, read_snapshot, template
from scripts.build.prepare_version_differences import DEFAULT_OUT, validate as validate_proposal
from src.core.common import source_path
from src.core.common import (ROOT, DataError, append_jsonl, digest, file_hash, load_config,
    load_environment, read_json, read_jsonl, utc_now, write_json, write_jsonl)
from src.core.evaluation import validate_dataset
from src.core.version_policy import validate_chunk


APIS = {"math.pow", "enum.StrEnum", "contextlib.chdir", "typing.Self", "math.cbrt"}
CORPUS = ROOT / "data/corpus/corpora/version_diff_history_final_20261127"
FROZEN = ROOT / "results/experiments/frozen/version_diff_history_final_20261127"
AUTHORIZATION = "duyệt 5 ghi chú bắt buộc cho math.pow, enum.StrEnum, contextlib.chdir, typing.Self, math.cbrt; sau đó chốt đáp án, tạo snapshot mới và chạy A/B/C."


def approved_notes(root, proposal, stamp):
    """Record owner approval separately from who actually checked source text."""
    histories = read_json(proposal / "history_reviews.json")
    selected = [h for h in histories if h["event_api"] in APIS]
    if len(selected) != len(APIS) or {h["event_api"] for h in selected} != APIS:
        raise DataError("Cần đúng 5 ghi chú được chủ dự án chỉ định")
    candidates = {c["candidate_id"]: c for c in read_jsonl(root / "data/corpus/history_candidates.jsonl")}
    manifest = {s["source_id"]: s for s in read_json(root / "data/corpus/manifest.json")}
    published, audit = [], []
    for note in selected:
        c = candidates[note["candidate_id"]]
        for key in ("text", "url", "source_id", "source_version", "source_sha256"):
            if note[key] != c[key]:
                raise DataError("Phiếu duyệt không khớp candidate: " + note["candidate_id"])
        source = manifest[c["source_id"]]
        if file_hash(root / source_path(source["local_path"])) != c["source_sha256"]:
            raise DataError("Nguồn HTML đã đổi sau chuẩn bị")
        record = dict(c, history_targets=["3.10", "3.11"], review_status="human_reviewed",
            reviewer="Chủ dự án (chấp thuận công bố sau bước đối chiếu nguồn tự động)",
            reviewed_at=stamp, approval_kind="owner_authorized_automated_source_review",
            source_checked_by="automated_source_check", independent_human_source_check=False,
            approved_scope=note["proposed_scope"], scope_caution=note["scope_caution"])
        published.append(record)
        audit.append(dict(record, event_api=note["event_api"], decision="approve",
                          authorization_text=AUTHORIZATION))
    return published, audit


def append_history(base_chunks, reviews, embedder):
    chunks = copy.deepcopy(base_chunks)
    known = {c["chunk_id"] for c in chunks}
    added = []
    for review in reviews:
        candidates = [c for c in chunks if c["source_id"] == review["source_id"]
                      and c.get("atomic_version_note") is True and c["text"] == review["text"]]
        if len(candidates) != 1 or review["candidate_id"] in known:
            raise DataError("Không tìm thấy ghi chú thường duy nhất hoặc ID lịch sử đã tồn tại")
        ordinary = candidates[0]
        history = {k: ordinary[k] for k in ("source_id", "source_version", "module", "section", "url", "parent_id", "text", "source_sha256")}
        history.update(chunk_id=review["candidate_id"], evidence_role="history_note",
            token_count=embedder.token_count(history["text"]),
            **{k: review[k] for k in ("history_targets", "review_status", "reviewer", "reviewed_at")})
        if history["token_count"] > embedder.max_seq_length:
            raise DataError("Ghi chú đã duyệt vượt cửa sổ embedding")
        validate_chunk(history)
        added.append(history)
        known.add(history["chunk_id"])
    return chunks + added, added


def finalize_questions(proposal, chunks_by_id, approved_ids, stamp):
    refs = {r["question_id"]: r for r in read_jsonl(proposal / "references.jsonl")}
    rows = []
    for split in ("dev", "test"):
        for original in read_jsonl(proposal / (split + ".jsonl")):
            ref = refs[original["question_id"]]
            if not set(ref["required_history_candidate_ids"]) <= set(approved_ids):
                raise DataError("Đáp án còn phụ thuộc ghi chú chưa duyệt")
            ids = ref["proposed_evidence_set_after_history_review"]
            row = dict(original, expected_action="answer", gold_claims=ref["reference_claims"],
                acceptable_evidence_sets=[ids], source_urls=ref["source_urls"],
                rationale="Đáp án chốt trước khi xem đầu ra; dùng nguồn thường đúng bản và 5 ghi chú được chủ dự án cho phép công bố.",
                review_status="automated_source_reviewed", reviewer="automated_source_check",
                reviewed_at=stamp, human_reviewed=False, owner_authorized=True,
                previous_expected_action=original["expected_action"], independent_benchmark=False)
            rows.append(row)
    for split in ("dev", "test"):
        validate_dataset([r for r in rows if r["split"] == split], [r for r in rows if r["split"] != split],
                         require_review=False, chunks_by_id=chunks_by_id)
    return rows


def prepare(corpus=CORPUS, frozen=FROZEN):
    if corpus.exists() or frozen.exists():
        raise DataError("Giữ nguyên snapshot đã tạo; dùng tên mới")
    baseline = validate_proposal(ROOT, DEFAULT_OUT)
    load_environment()
    import os
    if not os.environ.get("LLM_MODEL", "").strip():
        raise DataError("Chưa cấu hình model cho snapshot")
    stamp = utc_now()
    reviews, audit = approved_notes(ROOT, DEFAULT_OUT, stamp)
    from src.retrieval.embedding import SentenceEmbedder
    model = SentenceEmbedder(load_config())
    base_chunks = read_jsonl(ROOT / "data/corpus/chunks.jsonl")
    base_index = read_json(ROOT / "data/corpus/index/meta.json")
    for p, key in (("data/corpus/chunks.jsonl", "chunks_sha256"), ("data/corpus/index/vectors.npy", "vectors_sha256")):
        if file_hash(ROOT / p) != base_index[key]:
            raise DataError("Chỉ mục nền không khớp hash")
    if model.identity != base_index["embedding"]:
        raise DataError("Embedding nền không khớp")
    chunks, additions = append_history(base_chunks, reviews, model)
    rows = finalize_questions(DEFAULT_OUT, {c["chunk_id"]: c for c in chunks}, [c["chunk_id"] for c in additions], stamp)
    # Copy an isolated corpus: only five new embeddings, no re-chunking or
    # mutation of the 80,803 baseline chunks and their frozen experiments.
    corpus.mkdir(parents=True)
    for name in ("config.json", "requirements.txt", "requirements.lock.txt", "app.py"):
        shutil.copy2(ROOT / name, corpus / name)
    for folder in ("src", "scripts"):
        (corpus / folder).mkdir()
        for p in (ROOT / folder).rglob("*.py"):
            target = corpus / p.relative_to(ROOT)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, target)
    # Make directories before the corpus copies (including raw source files).
    (corpus / "data/corpus/index").mkdir(parents=True)
    for name in ("manifest.json", "parents.jsonl", "history_candidates.jsonl", "chunk_meta.json"):
        shutil.copy2(ROOT / "data/corpus" / name, corpus / "data/corpus" / name)
    for page in read_json(ROOT / "data/corpus/manifest.json"):
        source = ROOT / source_path(page["local_path"])
        if file_hash(source) != page["sha256"]:
            raise DataError("HTML nền đã đổi")
        destination = corpus / source_path(page["local_path"])
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)
    write_json(corpus / "data/corpus/history_reviews.json", reviews)
    write_jsonl(corpus / "data/corpus/chunks.jsonl", chunks)
    vectors = np.load(ROOT / "data/corpus/index/vectors.npy", allow_pickle=False)
    extra = model.encode([c["text"] for c in additions])
    combined = np.vstack((vectors, extra)).astype(np.float32, copy=False)
    np.save(corpus / "data/corpus/index/vectors.npy", combined, allow_pickle=False)
    index = dict(base_index, chunks_sha256=file_hash(corpus / "data/corpus/chunks.jsonl"),
                 vectors_sha256=file_hash(corpus / "data/corpus/index/vectors.npy"),
                 chunk_ids=[c["chunk_id"] for c in chunks], shape=list(combined.shape))
    index.pop("corpus_version")
    index["corpus_version"] = digest(index)
    write_json(corpus / "data/corpus/index/meta.json", index)
    chunk_meta = read_json(corpus / "data/corpus/chunk_meta.json")
    chunk_meta.update(chunks_sha256=index["chunks_sha256"], chunk_count=len(chunks),
        history_count=sum(c["evidence_role"] == "history_note" for c in chunks),
        history_reviews_sha256=file_hash(corpus / "data/corpus/history_reviews.json"),
        incremental_history_append=True, inherited_chunk_bound=chunk_meta["chunk_limit"])
    write_json(corpus / "data/corpus/chunk_meta.json", chunk_meta)
    # Symbol spans and existing vector positions are unchanged. Rebind the map
    # to the new, append-only index; the historical notes keep their API anchors.
    if (ROOT / "data/corpus/index/api_symbols.json").is_file():
        from src.retrieval.symbols import resolve_symbol_map
        mapping = read_json(ROOT / "data/corpus/index/api_symbols.json")
        mapping.update(base_corpus_version=index["corpus_version"], chunks_sha256=index["chunks_sha256"])
        mapping.pop("map_version")
        mapping["map_version"] = digest(mapping)
        resolve_symbol_map(mapping, chunks, index)
        write_json(corpus / "data/corpus/index/api_symbols.json", mapping)
    for split in ("dev", "test"):
        write_jsonl(corpus / ("data/benchmarks/" + split + ".jsonl"), [r for r in rows if r["split"] == split])
    write_json(corpus / "approval.json", {"recorded_at": stamp, "authorization_text": AUTHORIZATION,
        "approval_kind": "owner_authorized_automated_source_review", "independent_human_source_check": False,
        "question_gold_review": "automated_source_reviewed_not_independent_human_gold", "history": audit})
    write_json(corpus / "lineage.json", {"created_at": stamp, "base_corpus_version": base_index["corpus_version"],
        "base_chunks": len(base_chunks), "new_chunks": len(chunks), "added_history_ids": [c["chunk_id"] for c in additions],
        "base_chunks_unchanged": chunks[:len(base_chunks)] == base_chunks,
        "base_vectors_unchanged": bool(np.array_equal(combined[:len(vectors)], vectors)),
        "proposal_validation": baseline})
    # Warm up and check both sides of every gold set before freezing.
    from src.retrieval.retrieve import Retriever
    searcher = Retriever.load(corpus, model, load_config(corpus))
    model.encode(["warm up"])
    state = fingerprint(corpus)
    state["approval_sha256"] = file_hash(corpus / "approval.json")
    state["lineage_sha256"] = file_hash(corpus / "lineage.json")
    frozen.mkdir(parents=True)
    for split in ("dev", "test"):
        folder = frozen / split
        folder.mkdir()
        write_jsonl(folder / "questions.jsonl", [r for r in rows if r["split"] == split])
        plan = {"created_at": stamp, "split": split, "state": state, "fingerprint": digest(state),
            "questions_sha256": file_hash(folder / "questions.jsonl"), "seed": 2026, "repeats": 1,
            "review_policy": "owner_authorized_automated_source_review_not_independent_human_gold",
            "corpus_root": str(corpus), "corpus_version": searcher.corpus_version,
            "timing": "Embedding preloaded and warmed up; exact B draft/evidence reused by C; physical failures retained."}
        plan["snapshot_id"] = digest(plan)
        write_json(folder / "freeze.json", plan)
    validate_proposal(ROOT, DEFAULT_OUT)
    print({"corpus": str(corpus), "chunks": len(chunks), "history_notes": len(additions),
           "dev": sum(r["split"] == "dev" for r in rows), "test": sum(r["split"] == "test" for r in rows),
           "baseline_unchanged": True}, flush=True)


def current_state(corpus):
    state = fingerprint(corpus)
    state["approval_sha256"] = file_hash(corpus / "approval.json")
    state["lineage_sha256"] = file_hash(corpus / "lineage.json")
    return state


def run(corpus=CORPUS, frozen=FROZEN):
    load_environment()
    plans = {split: read_snapshot(frozen / split / "freeze.json") for split in ("dev", "test")}
    if any(current_state(corpus) != p["state"] for p in plans.values()):
        raise DataError("Snapshot đã thay đổi sau đóng băng")
    # Execute precisely the source code copied into the snapshot.
    for folder in ("src", "scripts"):
        for p in (corpus / folder).rglob("*.py"):
            if file_hash(p) != file_hash(ROOT / p.relative_to(corpus)):
                raise DataError("Mã thực thi khác mã đóng băng: " + p.name)
    from src.core.runtime import make_retriever
    from src.generation.llm_client import GeminiClient
    from src.core.pipeline import Pipeline
    config = load_config(corpus)
    searcher = make_retriever(config, corpus)
    searcher.embedder.encode(["warm up"])
    for split, plan in plans.items():
        folder = frozen / split
        if (folder / "RUN_STARTED.json").exists():
            raise DataError("Lượt đã bắt đầu; không ghi đè hoặc tự chạy lại")
        questions = read_jsonl(folder / "questions.jsonl")
        if file_hash(folder / "questions.jsonl") != plan["questions_sha256"]:
            raise DataError("Câu hỏi khác bản đóng băng")
        with (folder / "RUN_STARTED.json").open("x", encoding="utf-8") as stream:
            import json
            json.dump({"started_at": utc_now()}, stream)
        pipe = Pipeline(searcher, lambda: GeminiClient(config), config, log_path=folder / "trace.jsonl")
        rng = random.Random(plan["seed"])
        rng.shuffle(questions)
        completed = 0
        try:
            for q in questions:
                records = pipe.run_paired(q["question"], q["requested_versions"], q["question_id"], rng.choice(["AB", "BA"]))
                for r in records:
                    r.update(repetition=1, snapshot_id=plan["snapshot_id"], freeze_fingerprint=plan["fingerprint"])
                    append_jsonl(folder / "runs.jsonl", r)
                completed += 1
                print(split, completed, q["question_id"], {r["mode"]: r["status"] for r in records}, flush=True)
        finally:
            pipe.close()
            write_json(folder / "RUN_FINISHED.json", {"finished_at": utc_now(), "completed_question_runs": completed,
                                                      "expected_question_runs": len(questions)})


def summary(corpus=CORPUS, frozen=FROZEN):
    result = {"created_at": utc_now(), "kind": "paired_version_difference_exploratory_run",
        "human_scored_answers": False, "owner_authorized": True, "independent_benchmark": False,
        "corpus": str(corpus), "splits": {}}
    for split in ("dev", "test"):
        folder = frozen / split
        plan = read_snapshot(folder / "freeze.json")
        rows, questions = read_jsonl(folder / "runs.jsonl"), read_jsonl(folder / "questions.jsonl")
        if (len(rows) != 3 * len(questions) or len({(r["question_id"], r["mode"]) for r in rows}) != len(rows)
                or read_json(folder / "RUN_FINISHED.json")["completed_question_runs"] != len(questions)
                or any(r["snapshot_id"] != plan["snapshot_id"] for r in rows)):
            raise DataError("Lượt chưa đầy đủ hoặc không khớp snapshot")
        by_id = {r["run_id"]: r for r in rows}
        gold = {q["question_id"]: q for q in questions}
        for c in (r for r in rows if r["mode"] == "C"):
            b = by_id[c["paired_b_run_id"]]
            if c["evidence"] != b["evidence"] or c["draft_claims"] != b["draft_claims"]:
                raise DataError("C khác bản nháp B cùng lượt")
        modes = {}
        for mode in "ABC":
            selected = [r for r in rows if r["mode"] == mode]
            modes[mode] = {"statuses": dict(Counter(r["status"] for r in selected)),
                "complete_gold_id_sets": sum(any(set(ids) <= set(r["retrieved_ids"]) for ids in gold[r["question_id"]]["acceptable_evidence_sets"]) for r in selected),
                "answer_accuracy": None, "questions": len(questions)}
        result["splits"][split] = {"snapshot_id": plan["snapshot_id"], "records": len(rows), "modes": modes,
            "physical_calls": sum(r["usage"]["calls"] for r in rows if r["mode"] in "AC"), "paired_b_c_verified": True}
        if not (folder / "answer_reviews.jsonl").exists():
            template(type("Args", (), dict(runs=folder / "runs.jsonl", questions=folder / "questions.jsonl", out=folder / "answer_reviews.jsonl"))())
    validate_proposal(ROOT, DEFAULT_OUT)
    write_json(ROOT / "results/experiments/version_differences_run_20261127.json", result)
    print(result["splits"], flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "run", "summary"))
    parser.add_argument("--corpus", type=Path, default=CORPUS)
    parser.add_argument("--frozen", type=Path, default=FROZEN)
    args = parser.parse_args()
    {"prepare": prepare, "run": run, "summary": summary}[args.action](args.corpus, args.frozen)


if __name__ == "__main__":
    main()
