"""Suggest evidence to inspect; never promote AI proposals to reviewed gold."""
import argparse

from src.core.common import ROOT, DataError, file_hash, load_config, read_jsonl, write_json, write_jsonl
from src.core.runtime import make_retriever
from src.core.version_policy import eligible, prepare


def version_diagnostics(rows, chunks_by_id):
    """Count delivered passages per question, after the context-token budget."""
    modes = {}
    for mode in "AB":
        per_question = []
        for row in rows:
            policy = row["input_policy"]
            if policy["status"] != "ready":
                continue
            versions = policy["versions"]
            delivered = [chunks_by_id[cid] for cid in row["ranked_ids"][mode]]
            wrong_ids = [c["chunk_id"] for c in delivered if not any(eligible(c, v) for v in versions)]
            missing_versions = [v for v in versions if not any(eligible(c, v) for c in delivered)]
            per_question.append({"question_id": row["question_id"], "passages": len(delivered),
                                 "ineligible_ids": wrong_ids, "missing_versions": missing_versions})
        modes[mode] = {"ready_questions": len(per_question),
                       "delivered_passages": sum(q["passages"] for q in per_question),
                       "ineligible_passages": sum(len(q["ineligible_ids"]) for q in per_question),
                       "questions_with_ineligible_passages": sum(bool(q["ineligible_ids"]) for q in per_question),
                       "questions_covering_all_versions": sum(not q["missing_versions"] for q in per_question),
                       "per_question": per_question}
    return modes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", default="data/benchmarks/dev_evidence_candidates.jsonl")
    parser.add_argument("--summary-out", help="Ghi thêm số đếm nguồn đúng/sai phiên bản trên dev")
    args = parser.parse_args()
    target = ROOT / args.out
    if target.exists():
        raise DataError("File gợi ý đã có; chọn --out khác để giữ bản đang rà soát")
    summary_path = ROOT / args.summary_out if args.summary_out else None
    if summary_path and (summary_path.exists() or summary_path.resolve() == target.resolve()):
        raise DataError("Chọn đường dẫn mới riêng cho bảng đếm phiên bản")
    retriever = make_retriever(load_config())
    rows = []
    for question in read_jsonl(ROOT / "data/benchmarks/dev.jsonl"):
        request = prepare(question["question"], question["requested_versions"], "B")
        candidates = {}
        ranked_ids = {}
        if request["status"] == "ready":
            for mode in "AB":
                evidence = retriever.search(question["question"], request["versions"], mode)
                ranked_ids[mode] = [item["chunk_id"] for item in evidence]
                for evidence_item in evidence:
                    candidates[evidence_item["chunk_id"]] = {k: evidence_item[k] for k in ("chunk_id", "source_version", "section", "text", "url", "score", "evidence_role")}
        rows.append({"question_id": question["question_id"], "question": question["question"],
                     "notice": "Gợi ý truy xuất, chưa xác nhận đủ/đúng. Không chép thẳng thành gold.",
                     "review_status": "needs_human_review", "corpus_version": retriever.corpus_version,
                     "input_policy": request, "ranked_ids": ranked_ids,
                     "evidence_candidates": list(candidates.values())})
    write_jsonl(target, rows)
    if summary_path:
        chunks = {c["chunk_id"]: c for c in retriever.chunks}
        write_json(summary_path, {"split": "dev", "questions": len(rows), "corpus_version": retriever.corpus_version,
                                 "dev_sha256": file_hash(ROOT / "data/benchmarks/dev.jsonl"), "trace_sha256": file_hash(target),
                                 "modes": version_diagnostics(rows, chunks)})
    print("Đã tạo gợi ý nguồn cho {} câu phát triển; cần người mở nguồn và rà soát.".format(len(rows)))


if __name__ == "__main__":
    main()
