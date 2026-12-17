"""Freeze -> paired runs -> human scoring template -> numerical report."""
from __future__ import annotations

import argparse
import importlib.metadata
import json
import os
import random
import sys
import time
from pathlib import Path

from src.core.common import source_path
from src.core.common import (ROOT, DataError, append_jsonl, digest, file_hash, load_environment, parse_jsonl, read_json,
                        read_jsonl, utc_now, write_json, write_jsonl)
from src.core.evaluation import corpus_for_review, question_has_human_review, ratio, summarize, validate_dataset
from src.retrieval.query_terms import (QUERY_EXPANSION_CONFIG, VI_API_HINTS, VI_DEFINITION_COMPARE, VI_HYBRID,
                             VI_HYBRID_CONTEXT, VI_HYBRID_V2, VI_HYBRID_FACTS, VI_DISCOVERY, VI_E5, VI_E5_FALLBACK, VI_COVERAGE, VI_CONTIGUOUS, VI_ACCENTS, VI_ACCENTS_HYBRID, VI_BEHAVIOR, VI_DETAIL, VI_SPARSE, VI_FUSION, VI_RERANK, VI_CROSS, VI_TRANSLATE, VI_SECTION_COMPARE, VI_TECHNICAL_TERMS, VI_TYPED_COMPARE)
from src.core.version_policy import prepare
from src.generation.generate import prompt_version as generation_version
from src.verification.verify import prompt_version as verification_version


def fingerprint(root=ROOT):
    paths = [root / "config.json", root / "requirements.txt", root / "requirements.lock.txt", root / "app.py"]
    paths += sorted((root / "src").rglob("*.py")) + sorted((root / "scripts").rglob("*.py"))
    paths += [root / "data/corpus" / name for name in ("manifest.json", "chunks.jsonl", "parents.jsonl", "chunk_meta.json", "history_reviews.json")]
    paths += [root / "data/benchmarks" / name for name in ("dev.jsonl", "test.jsonl")]
    paths += [root / "data/corpus/index/meta.json", root / "data/corpus/index/vectors.npy"]
    if (root / "data/corpus/index/api_symbols.json").is_file():
        paths.append(root / "data/corpus/index/api_symbols.json")
    manifest = read_json(root / "data/corpus/manifest.json")
    paths += [root / source_path(page["local_path"]) for page in manifest]
    package_versions = {dist.metadata["Name"].lower(): dist.version for dist in importlib.metadata.distributions()
                if dist.metadata.get("Name")}
    return {"files": {path.relative_to(root).as_posix(): file_hash(path) for path in paths},
            "packages": package_versions, "python": sys.version, "model_id": os.environ.get("LLM_MODEL", ""),
            "llm_timeout_seconds": os.environ.get("LLM_TIMEOUT_SECONDS", "60"),
            "llm_max_attempts": os.environ.get("LLM_MAX_ATTEMPTS", "4"),
            "llm_total_timeout_seconds": os.environ.get("LLM_TOTAL_TIMEOUT_SECONDS", "180"),
            "llm_min_interval_seconds": os.environ.get("LLM_MIN_INTERVAL_SECONDS", "5"),
            "prompts": {"generate": generation_version(), "verify": verification_version()}}


def validate_questions(args):
    path = args.questions or ROOT / "data/benchmarks" / (args.split + ".jsonl")
    selected = read_jsonl(path)
    other = read_jsonl(ROOT / "data/benchmarks" / ("test.jsonl" if args.split == "dev" else "dev.jsonl"))
    check_sources = args.require_review or args.questions is not None
    if check_sources and not selected:
        raise DataError("Tập cần rà soát đang rỗng: " + args.split)
    if any(q.get("split") != args.split for q in selected) or any(q.get("split") == args.split for q in other):
        raise DataError("Nhãn split không khớp tên tập")
    chunks = corpus_for_review(ROOT) if check_sources else None
    summary = validate_dataset(selected, other, require_review=args.require_review, chunks_by_id=chunks)
    if args.questions is None:
        print(summary)
    else:
        pending = [q["question_id"] for q in selected if not question_has_human_review(q)]
        print(json.dumps({"split": args.split, "questions": len(selected),
                          "human_reviewed": len(selected) - len(pending), "pending_question_ids": pending},
                         ensure_ascii=False, indent=2))


def clause_alignment(pair, positions):
    first, second = (positions.get(cid) for cid in pair)
    if first is None or second is None:
        order = "incomplete"
    else:
        order = "ordered" if first < second else "reversed"
    return {"expected_ids": pair, "ranks": [first, second], "order": order, "top_two": (first, second) == (1, 2)}


def retrieval_report(args):
    from src.core.common import load_config
    from src.generation.generate import evidence_for_prompt
    from src.core.runtime import make_retriever

    dataset_path = getattr(args, "questions", None)
    allow_draft = getattr(args, "allow_draft", False)
    if allow_draft and dataset_path is None:
        raise DataError("--allow-draft cần --questions trỏ tới tập câu hỏi riêng")
    path = dataset_path or ROOT / "data/benchmarks" / (args.split + ".jsonl")
    questions_hash = file_hash(path)
    questions = read_jsonl(path)
    if not questions or any(q.get("split") != args.split for q in questions):
        raise DataError("Tập câu hỏi rỗng hoặc sai split: " + args.split)
    if any(q.get("expected_action") == "answer" and not (q.get("gold_claims") and q.get("acceptable_evidence_sets"))
           for q in questions):
        raise DataError("Câu có đáp án phải có gold_claims và bộ bằng chứng")
    config = load_config()
    if args.ranking:
        config["retrieval_ranking"] = args.ranking
    if expansion := getattr(args, "query_expansion", None):
        if expansion == "off":
            config.pop(QUERY_EXPANSION_CONFIG, None)
        else:
            config[QUERY_EXPANSION_CONFIG] = expansion
    retriever = make_retriever(config)
    validate_dataset(questions, require_review=not allow_draft,
                     chunks_by_id={c["chunk_id"]: c for c in retriever.chunks})
    profile = getattr(args, "profile", False)
    if profile:
        retriever.search("Hàm nào chuẩn hóa chuỗi Unicode?", ["3.11"], "B")
    hits = {"A": 0, "B": 0}
    alignment_counts = {mode: dict(ordered=0, reversed=0, incomplete=0, top_two=0) for mode in hits}
    answerable = sum(q["expected_action"] == "answer" for q in questions)
    rows = []
    for q in questions:
        request = prepare(q["question"], q["requested_versions"], "B")
        row = {"question_id": q["question_id"], "input_status": request["status"],
               "expected_action": q["expected_action"], "modes": {}}
        if request["status"] == "ready":
            for mode in hits:
                started = time.perf_counter() if profile else None
                details = {}
                if profile and config.get(QUERY_EXPANSION_CONFIG) == VI_E5_FALLBACK:
                    details["diagnostics"] = {"e5_passes": []}
                if profile and config.get(QUERY_EXPANSION_CONFIG) in (VI_COVERAGE, VI_CONTIGUOUS, VI_ACCENTS, VI_ACCENTS_HYBRID, VI_BEHAVIOR, VI_DETAIL, VI_SPARSE, VI_FUSION, VI_RERANK, VI_CROSS, VI_TRANSLATE):
                    details["diagnostics"] = {"api_candidates": []}
                evidence = retriever.search(q["question"], request["versions"], mode, **details)
                if profile:
                    elapsed_ms = (time.perf_counter() - started) * 1000
                ids = [e["chunk_id"] for e in evidence]
                positions = {cid: rank for rank, cid in enumerate(ids, 1)}
                rank = min((max(positions[cid] for cid in group) for group in q["acceptable_evidence_sets"]
                            if all(cid in positions for cid in group)), default=None)
                row["modes"][mode] = {"ranked_ids": ids, "first_complete_rank": rank}
                if profile:
                    serialized = json.dumps(evidence_for_prompt(evidence), ensure_ascii=False)
                    row["modes"][mode].update(ms=elapsed_ms, tokens=retriever.embedder.token_count(serialized),
                                              **details.get("diagnostics", {}))
                    if q.get("source_urls") and q["expected_action"] == "answer":
                        # Diagnostic only. Matching an anchor does not imply complete evidence.
                        row["modes"][mode]["first_source_url_rank"] = next(
                            (i for i, item in enumerate(evidence, 1) if item["url"] in q["source_urls"]), None)
                hits[mode] += q["expected_action"] == "answer" and rank is not None
        if "ordered_evidence_ids" in q:
            for mode in hits:
                result = row["modes"].setdefault(mode, {"ranked_ids": [], "first_complete_rank": None})
                positions = {cid: rank for rank, cid in enumerate(result["ranked_ids"], 1)}
                alignment = clause_alignment(q["ordered_evidence_ids"], positions)
                result["clause_alignment"] = alignment
                alignment_counts[mode][alignment["order"]] += 1
                alignment_counts[mode]["top_two"] += alignment["top_two"]
        rows.append(row)
    summary = {mode: ratio(count, answerable) for mode, count in hits.items()}
    if questions_hash != file_hash(path):
        raise DataError("Tập câu hỏi đã đổi trong lúc đo truy xuất")
    report_data = {"split": args.split, "questions_sha256": questions_hash,
                   "corpus_version": retriever.corpus_version, "config": config,
                   "hits_at_delivered_context": summary, "rows": rows}
    if config.get(QUERY_EXPANSION_CONFIG) in (VI_ACCENTS, VI_ACCENTS_HYBRID, VI_BEHAVIOR, VI_DETAIL, VI_SPARSE):
        report_data["accent_model"] = retriever.accents.identity
    if config.get(QUERY_EXPANSION_CONFIG) == VI_CROSS:
        report_data["cross_encoder"] = retriever.cross_encoder.identity
    if config.get(QUERY_EXPANSION_CONFIG) == VI_TRANSLATE:
        from src.retrieval.vi_translation import MODEL, REVISION
        report_data["translation_model"] = {"name": MODEL, "revision": REVISION}
    if config.get(QUERY_EXPANSION_CONFIG) in (VI_E5, VI_E5_FALLBACK, VI_FUSION, VI_RERANK, VI_CROSS):
        report_data["semantic_api"] = retriever.semantic_api.identity
    if profile:
        annotated_urls = [row for q, row in zip(questions, rows)
                          if q.get("source_urls") and q["expected_action"] == "answer"]
        report_data["any_source_url_at_delivered_context"] = {
            mode: ratio(sum(row["modes"].get(mode, {}).get("first_source_url_rank") is not None
                            for row in annotated_urls), len(annotated_urls)) for mode in hits}
    annotated = sum("ordered_evidence_ids" in q for q in questions)
    if annotated:
        report_data["clause_alignment"] = {"annotated_questions": annotated, "modes": alignment_counts}
    if dataset_path is not None:
        report_data.update(questions_file=str(path), draft_allowed=allow_draft,
                           review_statuses=sorted({q["review_status"] for q in questions}))
    if args.out:
        write_json(args.out, report_data)
    print(json.dumps(summary, indent=2))
    if annotated:
        print(json.dumps(report_data["clause_alignment"], indent=2))


def freeze(args):
    dataset_path = getattr(args, "questions", None)
    if dataset_path is None:
        questions = read_jsonl(ROOT / "data/benchmarks" / (args.split + ".jsonl"))
    else:
        dataset_path = Path(dataset_path)
        source_bytes = dataset_path.read_bytes()
        questions = parse_jsonl(source_bytes.decode("utf-8-sig"), dataset_path)
    other_questions = read_jsonl(ROOT / "data/benchmarks" / ("test.jsonl" if args.split == "dev" else "dev.jsonl"))
    if not questions:
        raise DataError("Tập câu hỏi rỗng; chuẩn bị và rà soát trước khi đóng băng")
    validate_dataset(questions, other_questions, require_review=True, chunks_by_id=corpus_for_review(ROOT))
    if any(q["split"] != args.split for q in questions) or any(q["split"] == args.split for q in other_questions):
        raise DataError("Nhãn split không khớp tên tập")
    state = fingerprint()
    if not state["model_id"]:
        raise DataError("Cấu hình LLM_MODEL trước khi đóng băng")
    if args.repeats < 1:
        raise DataError("repeats phải ít nhất 1")
    target = Path(args.out)
    if target.exists():
        raise DataError("Thư mục đóng băng đã tồn tại; chọn thư mục mới")
    target.mkdir(parents=True)
    frozen_questions = target / "questions.jsonl"
    if dataset_path is None:
        write_jsonl(frozen_questions, questions)
    else:
        frozen_questions.write_bytes(source_bytes)
    snapshot = {"created_at": utc_now(), "split": args.split, "state": state,
               "fingerprint": digest(state), "questions_sha256": file_hash(frozen_questions),
               "seed": args.seed, "repeats": args.repeats,
               "timing": "Nạp và warm-up embedding trước vòng đo; C = tổng B + kiểm chứng; p95 nearest rank"}
    if dataset_path is not None:
        snapshot["source_questions_file"] = dataset_path.name
    snapshot["snapshot_id"] = digest(snapshot)
    write_json(target / "freeze.json", snapshot)
    print("Đã đóng băng: " + str(target))


def read_snapshot(path):
    snapshot = read_json(path)
    if snapshot["fingerprint"] != digest(snapshot["state"]):
        raise DataError("Snapshot có fingerprint không nhất quán")
    if "snapshot_id" in snapshot:
        identity = digest({k: v for k, v in snapshot.items() if k != "snapshot_id"})
        if identity != snapshot["snapshot_id"]:
            raise DataError("Kế hoạch chạy đã thay đổi sau đóng băng")
    return snapshot


def run(args):
    from src.core.runtime import make_pipeline, make_retriever
    from src.core.common import load_config
    folder = Path(args.frozen)
    snapshot = read_snapshot(folder / "freeze.json")
    if not os.environ.get("GEMINI_API_KEY"):
        raise DataError("Cấu hình API key trên máy trước khi bắt đầu lượt thực nghiệm")
    if fingerprint() != snapshot["state"]:
        raise DataError("Mã, cấu hình, thư viện hoặc dữ liệu đã thay đổi sau đóng băng")
    if file_hash(folder / "questions.jsonl") != snapshot["questions_sha256"]:
        raise DataError("Tập câu hỏi đóng băng đã đổi")
    marker = folder / "RUN_STARTED.json"
    if marker.exists():
        raise DataError("Snapshot này đã bắt đầu chạy. Giữ log hiện có; tạo snapshot và công bố lần chạy mới nếu cần.")
    config = load_config()
    retriever = make_retriever(config)
    retriever.embedder.encode(["warm up"])
    questions = read_jsonl(folder / "questions.jsonl")
    # Exclusive marker also prevents two concurrent runs of the same experiment.
    with marker.open("x", encoding="utf-8") as stream:
        json.dump({"started_at": utc_now()}, stream)
    output = folder / "runs.jsonl"
    pipeline = make_pipeline(retriever_factory=lambda: retriever, log_path=folder / "trace.jsonl")
    randomizer = random.Random(snapshot["seed"])
    completed = 0
    try:
        for repetition in range(snapshot["repeats"]):
            shuffled = list(questions)
            randomizer.shuffle(shuffled)
            for question in shuffled:
                order = randomizer.choice(["AB", "BA"])
                records = pipeline.run_paired(question["question"], question["requested_versions"], question["question_id"], order)
                for record in records:
                    record.update(repetition=repetition + 1, freeze_fingerprint=snapshot["fingerprint"])
                    if "snapshot_id" in snapshot:
                        record["snapshot_id"] = snapshot["snapshot_id"]
                    append_jsonl(output, record)
                completed += 1
                print("{} lượt câu hỏi đã hoàn thành".format(completed), flush=True)
    finally:
        pipeline.close()
        write_json(folder / "RUN_FINISHED.json", {"finished_at": utc_now(), "completed_question_runs": completed,
                   "expected_question_runs": len(questions) * snapshot["repeats"]})


def match_gold_question(record, questions_by_id):
    question_id = record.get("question_id")
    if question_id not in questions_by_id:
        raise DataError("Log chứa câu hỏi không có trong gold: " + str(question_id))
    question = questions_by_id[question_id]
    if record.get("question") != question["question"]:
        raise DataError(f"Nội dung câu hỏi trong log khác gold: {question_id} (mode {record.get('mode')})")
    return question


def template(args):
    records = read_jsonl(args.runs)
    questions_by_id = {question["question_id"]: question for question in read_jsonl(args.questions)}
    review_rows = []
    for record in records:
        question = match_gold_question(record, questions_by_id)
        review_rows.append({"run_id": record["run_id"], "question_id": record["question_id"], "mode": record["mode"],
                     "requested_versions": record.get("requested_versions", question.get("requested_versions", [])),
                     "question": record["question"], "expected_action": question["expected_action"], "gold_claims": question["gold_claims"],
                     "system_status": record["status"], "system_answer": record["answer"], "claims": record["claims"],
                     "evidence": record["evidence"], "answer_correct": None, "version_error": None,
                     "citation_links_correct": None, "citation_links_total": sum(len(claim["evidence_ids"]) for claim in record["claims"]),
                     "claims_supported": None, "claims_total": len(record["claims"]), "retrieval_sufficient": None,
                     "review_status": "needs_human_review", "reviewer": "", "reviewed_at": "", "notes": ""})
    if Path(args.out).exists():
        raise DataError("Không ghi đè phiếu chấm đã có")
    if getattr(args, "blind", False):
        for row in review_rows:
            del row["mode"]
        random.SystemRandom().shuffle(review_rows)
    write_jsonl(args.out, review_rows)
    print("Đã tạo phiếu chấm; xem mục Chấm điểm thủ công trong README.md")


def report(args):
    records, questions, reviews = read_jsonl(args.runs), read_jsonl(args.questions), read_jsonl(args.reviews)
    validate_dataset(questions, require_review=True)
    questions_by_id = {question["question_id"]: question for question in questions}
    for record in records:
        match_gold_question(record, questions_by_id)
    # Require all A/B/C for every question/repetition; incomplete experiments are
    # visible as errors, not denominators quietly shrinking to successful rows.
    repetitions = {record.get("repetition", 1) for record in records}
    folder = Path(args.runs).parent
    snapshot_path = folder / "freeze.json"
    finished = folder / "RUN_FINISHED.json"
    if snapshot_path.exists() or any("repetition" in record or "freeze_fingerprint" in record for record in records):
        if not snapshot_path.is_file() or not finished.is_file():
            raise DataError("Log thực nghiệm cần freeze.json và RUN_FINISHED.json cùng thư mục")
        snapshot = read_snapshot(snapshot_path)
        if any(record.get("freeze_fingerprint") != snapshot["fingerprint"]
               or record.get("snapshot_id") != snapshot.get("snapshot_id") for record in records):
            raise DataError("Log không thuộc snapshot đã chỉ định")
        if file_hash(args.questions) != snapshot["questions_sha256"]:
            raise DataError("Gold đã thay đổi so với tập câu hỏi đóng băng")
        repeats = snapshot["repeats"]
        if type(repeats) is not int or repeats < 1:
            raise DataError("Số lần lặp trong snapshot không hợp lệ")
        repetitions = range(1, repeats + 1)
        if any(type(record.get("repetition")) is not int for record in records):
            raise DataError("Log đóng băng thiếu số thứ tự lần lặp hợp lệ")
        if read_json(finished)["expected_question_runs"] != repeats * len(questions_by_id):
            raise DataError("Số lượt dự kiến không khớp snapshot")
    identities = [(record["question_id"], record.get("repetition", 1), record["mode"]) for record in records]
    expected = {(question_id, repetition, mode) for question_id in questions_by_id for repetition in repetitions for mode in "ABC"}
    if not records or len(set(identities)) != len(identities) or set(identities) != expected:
        raise DataError("Log chưa đủ A/B/C cho mọi câu hoặc có lượt bị trùng")
    run_lookup = {record["run_id"]: record for record in records}
    if len({record.get("freeze_fingerprint") for record in records}) != 1:
        raise DataError("Không gộp kết quả của nhiều snapshot vào cùng phép so sánh")
    if finished.exists():
        finish = read_json(finished)
        if finish["completed_question_runs"] != finish["expected_question_runs"]:
            raise DataError("Lượt chạy chưa đủ số lần lặp đã định trước")
    for record in records:
        if record["mode"] == "C":
            b_record = run_lookup.get(record.get("paired_b_run_id"))
            if (not b_record or b_record["mode"] != "B" or b_record["question_id"] != record["question_id"]
                    or b_record.get("repetition", 1) != record.get("repetition", 1)
                    or b_record["draft_claims"] != record["draft_claims"] or b_record["evidence"] != record["evidence"]
                    or record["latency_ms"] < b_record["latency_ms"] or record["usage"]["calls"] < b_record["usage"]["calls"]):
                raise DataError("Kết quả C không khớp bản nháp, bằng chứng hoặc chi phí của B")
    group_metrics = {"all": summarize(records, questions, reviews)}
    for group in sorted({question["group_id"] for question in questions}):
        group_questions = [question for question in questions if question["group_id"] == group]
        group_question_ids = {question["question_id"] for question in group_questions}
        group_records = [record for record in records if record["question_id"] in group_question_ids]
        run_ids = {record["run_id"] for record in group_records}
        group_metrics[group] = summarize(group_records, group_questions, [review for review in reviews if review["run_id"] in run_ids])
    write_json(args.out, group_metrics)
    lines = ["# Kết quả thực nghiệm", "", "N/A: mẫu số bằng 0 hoặc chưa chấm đủ. Đọc cùng số đếm trong JSON.", "",
             "| Chỉ số | A | B | C |", "|---|---|---|---|"]
    metrics = group_metrics["all"]
    for name in ("accuracy_gold_answerable", "accuracy_when_answered", "coverage_all", "coverage_gold_answerable",
                 "version_error_rate", "citation_precision", "citation_completeness", "action_accuracy", "retrieval_sufficient", "error_rate"):
        metric_cells = []
        for mode in "ABC":
            metric = metrics[mode][name]
            value = "N/A" if metric["value"] is None else "{:.1%}".format(metric["value"])
            metric_cells.append("{} ({}/{})".format(value, metric["numerator"], metric["denominator"]))
        lines.append("| " + " | ".join([name] + metric_cells) + " |")
    lines.extend(["", "## Kiểm chứng trên các lượt B đã trả lời", "",
                  "| Người chấm đánh giá B | C giữ câu trả lời | C từ chối do thiếu bằng chứng | C gặp lỗi |",
                  "|---|---:|---:|---:|"])
    for grade, label in (("correct", "B đúng"), ("incorrect", "B sai"), ("pending_review", "B chưa chấm")):
        counts = metrics["C"]["paired_verification"][grade]
        lines.append(f'| {label} | {counts["answer"]} | {counts["insufficient_evidence"]} | {counts["error"]} |')
    paired = metrics["C"]["paired_verification"]
    blocked_incorrect = paired["incorrect"]["insufficient_evidence"]
    blocked_correct = paired["correct"]["insufficient_evidence"]
    scored_b = sum(paired["correct"].values()) + sum(paired["incorrect"].values())
    lines.extend(["", f"Trong **{scored_b}** lượt B đã trả lời và đã chấm, "
                  f"C chặn đúng **{blocked_incorrect}** và chặn nhầm **{blocked_correct}**."])
    Path(args.out).with_suffix(".md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("Đã tổng hợp từ log và phiếu chấm, không dùng verifier làm giám khảo.")


def main():
    load_environment()
    parser = argparse.ArgumentParser(description=__doc__)
    subcommands = parser.add_subparsers(dest="command", required=True)
    command_parser = subcommands.add_parser("validate")
    command_parser.add_argument("--require-review", action="store_true")
    command_parser.add_argument("--split", choices=["dev", "test"], default="dev")
    command_parser.add_argument("--questions", type=Path, help="Kiểm tra tập JSONL riêng với corpus và split đối diện")
    command_parser = subcommands.add_parser("retrieval", help="Đo độ phủ nguồn bằng embedding cục bộ")
    command_parser.add_argument("--profile", action="store_true",
                                help="Đo thời gian tìm sau khởi động và token ngữ cảnh theo tokenizer embedding")
    command_parser.add_argument("--split", choices=["dev", "test"], default="dev")
    command_parser.add_argument("--questions", type=Path, help="Đo riêng một bộ câu hỏi JSONL cho split đã chọn")
    command_parser.add_argument("--allow-draft", action="store_true",
                                help="Cho phép đo offline tập riêng đang chờ người duyệt")
    command_parser.add_argument("--ranking", choices=["cosine", "api_anchor", "api_anchor_context"])
    command_parser.add_argument("--query-expansion", choices=["off", VI_TECHNICAL_TERMS, VI_API_HINTS, VI_HYBRID, VI_HYBRID_CONTEXT, VI_HYBRID_V2, VI_HYBRID_FACTS, VI_DISCOVERY, VI_E5, VI_E5_FALLBACK, VI_COVERAGE, VI_CONTIGUOUS, VI_ACCENTS, VI_ACCENTS_HYBRID, VI_BEHAVIOR, VI_DETAIL, VI_SPARSE, VI_FUSION, VI_RERANK, VI_CROSS, VI_TRANSLATE, VI_SECTION_COMPARE, VI_DEFINITION_COMPARE, VI_TYPED_COMPARE],
                                help="Chọn cách bổ sung thuật ngữ cho lượt đo này")
    command_parser.add_argument("--out", help="Ghi JSON gồm thứ hạng nguồn của từng câu")
    command_parser = subcommands.add_parser("freeze")
    command_parser.add_argument("--split", choices=["dev", "test"], required=True)
    command_parser.add_argument("--questions", type=Path, help="Đóng băng tệp JSONL đã duyệt cho split đã chọn")
    command_parser.add_argument("--out", required=True)
    command_parser.add_argument("--repeats", type=int, default=1)
    command_parser.add_argument("--seed", type=int, default=2026)
    command_parser = subcommands.add_parser("run")
    command_parser.add_argument("--frozen", required=True)
    command_parser = subcommands.add_parser("review-template")
    command_parser.add_argument("--runs", required=True)
    command_parser.add_argument("--questions", required=True)
    command_parser.add_argument("--out", required=True)
    command_parser.add_argument("--blind", action="store_true", help="Ẩn nhãn A/B/C và xáo thứ tự phiếu")
    command_parser = subcommands.add_parser("summarize")
    for option in ("runs", "questions", "reviews", "out"):
        command_parser.add_argument("--" + option, required=True)
    args = parser.parse_args()
    {"validate": validate_questions, "freeze": freeze, "run": run, "review-template": template,
     "summarize": report, "retrieval": retrieval_report}[args.command](args)


if __name__ == "__main__":
    main()
