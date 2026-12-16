"""Prepare source excerpts and import human decisions into a separate gold dataset."""
import argparse
from pathlib import Path
from textwrap import indent

from src.core.common import source_path
from src.core.common import ROOT, STDLIB_ROOT, DataError, digest, file_hash, parse_jsonl, read_json, read_jsonl, write_jsonl
from src.core.evaluation import corpus_for_review, validate_dataset
from src.core.version_policy import validate_chunk


def claim_evidence(question, evidence):
    mappings = question.get("claim_sources")
    if mappings is None:
        return [[] for _ in question["gold_claims"]]
    error = "Nguồn theo từng ý không khớp câu " + question["question_id"]
    if (not isinstance(mappings, list)
            or not all(isinstance(mapping, dict) for mapping in mappings)
            or [mapping.get("claim") for mapping in mappings] != question["gold_claims"]):
        raise DataError(error)
    result = []
    for mapping in mappings:
        sources = mapping.get("sources")
        if not isinstance(sources, list) or not sources:
            raise DataError(error)
        ids = []
        for source in sources:
            if not isinstance(source, dict) or not isinstance(source.get("chunk_id"), str):
                raise DataError(error)
            chunk = evidence.get(source["chunk_id"])
            if chunk is None or any(source.get(field) != chunk[field]
                                    for field in ("source_version", "url", "source_sha256")):
                raise DataError(error)
            ids.append(source["chunk_id"])
        result.append(list(dict.fromkeys(ids)))
    return result


def load_review(root, questions_path, split):
    original = questions_path.read_bytes()
    questions = parse_jsonl(original.decode("utf-8-sig"), questions_path)
    split_root = ROOT if root == STDLIB_ROOT else root
    opposite = read_jsonl(split_root / "data/benchmarks" / ("test.jsonl" if split == "dev" else "dev.jsonl"))
    if not questions or any(q.get("split") != split for q in questions) or any(q.get("split") == split for q in opposite):
        raise DataError("Tập câu hỏi rỗng hoặc sai split")
    chunks = corpus_for_review(root)
    validate_dataset(questions, opposite, require_review=False, chunks_by_id=chunks)
    selected = {
        q["question_id"]: {cid: chunks[cid] for evidence_set in q["acceptable_evidence_sets"] for cid in evidence_set}
        for q in questions
    }
    cited = {cid: chunk for evidence in selected.values() for cid, chunk in evidence.items()}
    if cited:
        manifest = {page["source_id"]: page for page in read_json(root / "data/corpus/manifest.json")}
        checked = {}
        for chunk in cited.values():
            validate_chunk(chunk)
            source_id = chunk["source_id"]
            page = manifest.get(source_id)
            if page is None or page["source_version"] != chunk["source_version"]:
                raise DataError(f"Nguồn của {chunk['chunk_id']} thiếu hoặc sai phiên bản trong manifest")
            if source_id not in checked:
                checked[source_id] = file_hash(root / source_path(page["local_path"]))
            if checked[source_id] != page["sha256"] or checked[source_id] != chunk.get("source_sha256"):
                raise DataError(f"SHA-256 của HTML nguồn không khớp cho {chunk['chunk_id']}")
    for question in questions:
        claim_evidence(question, selected[question["question_id"]])
    identity = digest({"questions_sha256": digest(original), "evidence": cited})
    return questions, opposite, chunks, selected, identity


def render_review(questions, evidence_by_question, identity):
    lines = ["# Phiếu duyệt đáp án chuẩn", "", f"Bộ câu hỏi gồm **{len(questions)}** câu.", "",
             f"Mã đối chiếu bộ câu hỏi và nguồn `{identity}`.", "",
             "Đối chiếu từng ý, hành động mong đợi và phạm vi phiên bản với các đoạn nguồn bên dưới.",
             "Điền `decision` là `approve`, `revise` hoặc `reject` trong `question_reviews.jsonl`. "
             "Ghi tên và ngày duyệt thực tế trong `reviewer` và `reviewed_at`. "
             "Nếu cần sửa, ghi nội dung trong `notes`, cập nhật bản đề riêng và tạo phiếu mới.", ""]
    for number, question in enumerate(questions, 1):
        qid = question["question_id"]
        versions = ", ".join(question["requested_versions"]) or "Theo nội dung câu hỏi"
        evidence = evidence_by_question[qid]
        lines += [f"## {number}. {qid}", "", question["question"], "",
                  f"Phiên bản yêu cầu **{versions}**. Hành động mong đợi `{question['expected_action']}`.", ""]
        for claim, ids in zip(question["gold_claims"], claim_evidence(question, evidence)):
            refs = " · ".join(f"`{cid}`" for cid in ids)
            lines.append(f"- {claim}" + (f" — {refs}" if refs else ""))
        lines.append("")
        if question.get("rationale"):
            lines.extend([question["rationale"], ""])
        for index, group in enumerate(question["acceptable_evidence_sets"], 1):
            lines.extend([f"Bộ bằng chứng {index} gồm " + ", ".join(f"`{cid}`" for cid in group) + ".", ""])
        for cid, chunk in evidence.items():
            url = chunk["url"]
            lines += [f"### {cid} · Python {chunk['source_version']}", "",
                      f"[Tài liệu Python](<{url}>)", ""]
            if chunk["history_targets"]:
                lines.extend(["Áp dụng cho ghi chú lịch sử Python " + ", ".join(chunk["history_targets"]) + ".", ""])
            lines.extend([indent(chunk["text"], "    "), ""])
    return "\n".join(lines)


def prepare(root, args):
    questions, _, _, evidence, identity = load_review(root, args.questions, args.split)
    preview = render_review(questions, evidence, identity)
    decisions = [{"question_id": question["question_id"], "review_sha256": identity, "decision": None,
                  "reviewer": "", "reviewed_at": "", "notes": ""} for question in questions]
    args.out.mkdir(parents=True)
    (args.out / "REVIEW.md").write_text(preview, encoding="utf-8")
    write_jsonl(args.out / "question_reviews.jsonl", decisions)
    print(f"Đã tạo phiếu cho {len(questions)} câu tại {args.out}")


def approved_questions(questions, reviews, identity):
    """Reconstruct the exact records authorized by the reviewers."""
    by_id = {row.get("question_id"): row for row in reviews if isinstance(row.get("question_id"), str)}
    if len(by_id) != len(reviews) or set(by_id) != {q["question_id"] for q in questions}:
        raise DataError("Phiếu duyệt thiếu, trùng hoặc thừa question_id")
    if any(row.get("review_sha256") != identity for row in reviews):
        raise DataError("Bộ câu hỏi hoặc nguồn đã đổi từ lúc tạo phiếu")
    pending = [qid for qid, review in by_id.items() if review.get("decision") != "approve"]
    if pending:
        raise DataError("Các câu còn chờ duyệt hoặc cần sửa: " + ", ".join(pending))
    approved = []
    for question in questions:
        qid = question["question_id"]
        review = by_id[qid]
        reviewer, reviewed_at = review.get("reviewer"), review.get("reviewed_at")
        if not all(isinstance(field, str) and field.strip() for field in (reviewer, reviewed_at)):
            raise DataError("Phiếu duyệt thiếu tên hoặc ngày: " + qid)
        approved.append(dict(question, review_status="human_reviewed", human_reviewed=True, review_sha256=identity,
                             reviewer=reviewer.strip(), reviewed_at=reviewed_at.strip()))
    return approved


def apply(root, args):
    questions, opposite, chunks, _, identity = load_review(root, args.questions, args.split)
    approved = approved_questions(questions, read_jsonl(args.reviews), identity)
    validate_dataset(approved, opposite, require_review=True, chunks_by_id=chunks)
    args.out.mkdir(parents=True)
    write_jsonl(args.out / "questions.jsonl", approved)
    print(f"Đã lưu {len(approved)} câu được duyệt tại {args.out / 'questions.jsonl'}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for action in ("prepare", "apply"):
        command = commands.add_parser(action)
        command.add_argument("--stdlib", action="store_true", help="Dùng kho thư viện chuẩn 3.10–3.12")
        command.add_argument("--split", choices=("dev", "test"), required=True)
        command.add_argument("--questions", type=Path, required=True)
        command.add_argument("--out", type=Path, required=True, help="Thư mục đầu ra mới")
        if action == "apply":
            command.add_argument("--reviews", type=Path, required=True)
    args = parser.parse_args()
    try:
        {"prepare": prepare, "apply": apply}[args.command](STDLIB_ROOT if args.stdlib else ROOT, args)
    except (DataError, OSError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
