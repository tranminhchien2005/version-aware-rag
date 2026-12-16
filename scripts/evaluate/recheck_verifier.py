"""Run the current verifier on every saved B draft from a completed experiment."""
import argparse
import os
from collections import Counter
from pathlib import Path

from scripts.evaluate.cli import read_snapshot
from src.core.common import DataError, digest, file_hash, load_environment, read_json, read_jsonl, write_json
from src.generation.llm_client import GeminiClient
from src.core.pipeline import Pipeline
from src.verification.verify import prompt_version


def load_pairs(folder, snapshot):
    questions_path = folder / "questions.jsonl"
    if file_hash(questions_path) != snapshot["questions_sha256"]:
        raise DataError("Tập câu hỏi khác snapshot")
    questions = read_jsonl(questions_path)
    question_texts = {q["question_id"]: q["question"] for q in questions}
    expected = {(q["question_id"], rep) for q in questions for rep in range(1, snapshot["repeats"] + 1)}
    marker = read_json(folder / "RUN_FINISHED.json")
    if (not expected or len(question_texts) != len(questions)
            or not all(marker[key] == len(expected) for key in ("completed_question_runs", "expected_question_runs"))):
        raise DataError("Lượt chạy gốc chưa hoàn tất")
    records = {}
    for r in read_jsonl(folder / "runs.jsonl"):
        if r["mode"] not in ("B", "C"):
            continue
        key = (r["question_id"], r["repetition"], r["mode"])
        if (key in records or r["question"] != question_texts.get(r["question_id"])
                or r["freeze_fingerprint"] != snapshot["fingerprint"]
                or r.get("snapshot_id") != snapshot.get("snapshot_id")):
            raise DataError("Bản ghi trùng hoặc khác snapshot")
        records[key] = r
    if set(records) != {(qid, rep, mode) for qid, rep in expected for mode in ("B", "C")}:
        raise DataError("Thiếu hoặc thừa cặp B/C")
    pairs = []
    for key in sorted(expected):
        b, c = records[(*key, "B")], records[(*key, "C")]
        if (b["run_id"] != c["paired_b_run_id"] or b["draft_claims"] != c["draft_claims"]
                or b["evidence"] != c["evidence"] or b["question"] != c["question"]):
            raise DataError(f"Cặp B/C gốc không khớp ở {key}")
        pairs.append((b, c))
    return pairs


def failed_verifications(pairs, previous, source_hash):
    if previous["source_runs_sha256"] != source_hash or previous["verifier_prompt"] != prompt_version():
        raise DataError("Lượt thử lại phải dùng cùng log B và phiên bản bộ kiểm chứng")
    rows = previous["rows"]
    by_draft = {row["b_run_id"]: row for row in rows}
    if len(by_draft) != len(rows) or set(by_draft) != {b["run_id"] for b, _ in pairs}:
        raise DataError("Bảng kết quả trước thiếu hoặc trùng bản B")
    selected = []
    for b, _ in pairs:
        row = by_draft[b["run_id"]]
        if (b["status"] == "answer" and row["c_status"] == "error"
                and (row["error"] or {}).get("type") == "LLMError"):
            selected.append((b, {"run_id": row["c_run_id"], "status": row["c_status"]}))
    return selected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--frozen", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path, help="Thư mục mới chứa trace và summary.json")
    parser.add_argument("--retry-errors-from", type=Path, help="Chỉ thử lại lỗi LLM ở bước C của lượt kiểm chứng đầy đủ này")
    args = parser.parse_args()
    load_environment()
    snapshot = read_snapshot(args.frozen / "freeze.json")
    pairs = load_pairs(args.frozen, snapshot)
    config = pairs[0][0]["config"]
    config_version = digest(config)
    if any(b["config"] != config or b["config_version"] != config_version for b, _ in pairs):
        raise DataError("Cấu hình của các bản B trong snapshot không nhất quán")
    source_hash = file_hash(args.frozen / "runs.jsonl")
    if args.retry_errors_from:
        pairs = failed_verifications(pairs, read_json(args.retry_errors_from / "summary.json"), source_hash)
    if snapshot["state"]["model_id"] != os.environ.get("LLM_MODEL", "").strip():
        raise DataError("Model hiện tại khác model đã đóng băng")
    if any(b["status"] == "answer" for b, _ in pairs) and not os.environ.get("GEMINI_API_KEY", "").strip():
        raise DataError("Thiếu GEMINI_API_KEY để kiểm chứng các bản nháp có câu trả lời")
    args.out.mkdir(parents=True, exist_ok=False)
    pipeline = Pipeline(None, lambda: GeminiClient(config), config, log_path=args.out / "trace.jsonl")
    rows = []
    try:
        for b, old in pairs:
            draft = {k: v for k, v in b.items() if k not in ("freeze_fingerprint", "snapshot_id")}
            c = pipeline.verify_b(draft)
            if (c["error"] or {}).get("type") == "LogError":
                raise DataError("Không ghi được trace của lượt kiểm chứng")
            rows.append({"question_id": b["question_id"], "repetition": b["repetition"],
                         "b_run_id": b["run_id"], "previous_c_run_id": old["run_id"], "c_run_id": c["run_id"],
                         "b_status": b["status"], "previous_c_status": old["status"], "c_status": c["status"],
                         "question_coverage": c.get("question_coverage"), "error": c["error"],
                         "additional_calls": c["incremental_usage"]["calls"]})
            print(b["question_id"], c["status"], flush=True)
    finally:
        pipeline.close()
    write_json(args.out / "summary.json", {"source_snapshot": snapshot.get("snapshot_id", snapshot["fingerprint"]),
               "source_runs_sha256": source_hash, "verifier_prompt": prompt_version(),
               "retry_errors_from": str(args.retry_errors_from) if args.retry_errors_from else None,
               "total": len(rows), "statuses": dict(Counter(r["c_status"] for r in rows)), "rows": rows})


if __name__ == "__main__":
    main()
