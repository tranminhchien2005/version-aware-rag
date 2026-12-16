"""Prepare an unreviewed P1.4 draft using local sources only."""
from collections import Counter, defaultdict
from itertools import product

from scripts.audit.gold_review import load_review
from src.core.common import ROOT, STDLIB_ROOT, DataError, file_hash, read_json, read_jsonl, write_json, write_jsonl

DATA = ROOT / "data/benchmarks"
DRAFT = DATA / "p14_48_20261215"
FIELDS = ("chunk_id", "source_version", "url", "source_sha256")


def family(c):
    return c["url"].split("/")[-1].split(".")[0].split("-")[0]


def historical_splits():
    """Use precisely the inputs of the original P1.4 audit, even after relocation."""
    hashes = read_json(DRAFT / "checked_splits.json")
    original = read_json(DRAFT / "audit.json")["checked_splits"]
    expected = {name.replace("data/", "data/benchmarks/", 1) for name in original}
    if len(expected) != 27 or set(hashes) != expected:
        raise DataError("Danh sách đối chiếu P1.4 khác biên bản gốc")
    for name, checksum in hashes.items():
        path = ROOT / name
        if not path.is_file() or file_hash(path) != checksum:
            raise DataError(f"Sai SHA-256 hoặc thiếu dữ liệu P1.4: {name}")
        yield path


def check_split(chunks, families):
    files = list(historical_splits())
    used = set()
    for path in files:
        for row in read_jsonl(path):
            used.add(row.get("subject", "").split(".")[0])
            for group in row.get("acceptable_evidence_sets", []):
                used.update(family(chunks[i]) for i in group if i in chunks)
    overlap = used.intersection(families)
    if overlap:
        raise DataError(f"Trùng họ API với dữ liệu trước đó {overlap}")
    return sorted("data/" + p.relative_to(DATA).as_posix() for p in files)


def preview(rows, evidence, summary):
    lines = ["# P1.4 · Duyệt 48 câu hỏi", "",
             "Bản nháp chờ duyệt. Kiểm tra từng câu, đáp án và đoạn tiếng Anh đi kèm. "
             "Nếu cần sửa, ghi số câu và nội dung cần thay.", "",
             "01–16 mô tả · 17–24 nêu API · 25–36 so sánh · 37–42 Python 3.12 · 43–48 câu đã sửa.", "",
             "Cả 48 câu đều có đáp án. [Phiếu đầy đủ](review/REVIEW.md) liệt kê mọi bộ bằng chứng. "
             "Với câu so sánh, cần ít nhất một đoạn phù hợp cho mỗi phiên bản.", "",
             f"Mã đối chiếu `{summary['review_sha256']}`.", ""]
    for n, row in enumerate(rows, 1):
        lines.extend([f"## {n:02} · {row['subject']}", "", row["question"], ""])
        if row["rationale"]:
            choice = ", ".join(row["requested_versions"]) or "Chưa chọn"
            lines.extend([f"Phiên bản trên giao diện **{choice}**", "",
                          f"`{row['expected_action']}` — {row['rationale']}", ""])
        sources = evidence[row["question_id"]]
        for mapping in row["claim_sources"]:
            lines.extend([mapping["claim"], ""])
            for cid in row["acceptable_evidence_sets"][0]:
                if not any(s["chunk_id"] == cid for s in mapping["sources"]):
                    continue
                c = sources[cid]
                text = c["text"].strip().replace("Extra bytes in the\ninput", "Extra bytes in the input")
                lines.extend([f"[Python {c['source_version']}](<{c['url']}>) · "
                              f"`{cid}`", "", "````text", text, "````", ""])
        if n in (29, 30, 35):
            note = next(c for c in sources.values() if c["source_version"] == "3.12"
                        and c["chunk_id"].startswith("note_")
                        and "Changed in version 3.12: The deprecated" in c["text"])
            change = " ".join(note["text"].split("\n", 1)[1].split()).replace(" ,", ",")
            lines.extend([f"**Ghi chú thay đổi** · [Python 3.12](<{note['url']}>) · "
                          f"`{note['chunk_id']}`", "", "> " + change, ""])
        if n == 46:
            lines.extend(["Trong câu hỏi, `line` là chuỗi lệnh truyền theo vị trí. "
                          "Tài liệu ghi chữ ký `Cmd.onecmd(str)`.", ""])
    (DRAFT / "DUYET_NGUON.md").write_text("\n".join(lines), encoding="utf8")


def build():
    chunks = read_jsonl(STDLIB_ROOT / "data/corpus/chunks.jsonl")
    lookup = defaultdict(list)
    for c in chunks:
        if c["evidence_role"] == "ordinary":
            lookup[c["url"].partition("#")[2], c["source_version"]].append(c)
    rows, families = [], set()
    for number, line in enumerate((DRAFT / "draft.tsv").read_text(encoding="utf8").splitlines(), 1):
        api, versions, kind, question, *answers = line.split("\t")
        family_id = api.split(".")[0]
        families.add(family_id)
        vs = versions.split(",") if versions else []
        policy = kind in {"clarify", "out_of_scope", "insufficient_evidence"}
        pair = kind == "comparison"
        mappings, groups, urls = [], [], []
        if not policy:
            if not question.startswith("Trong Python "):
                question = "Python " + " và ".join(vs) + " — " + question
            for i, v in enumerate(vs):
                candidates = lookup[api, v]
                if not candidates:
                    raise DataError(f"Thiếu nguồn {api} {v}")
                if pair:
                    signature = candidates[0]["section"]
                    if api == "compileall.compile_dir":
                        matches = [c for c in candidates if "force=False" in c["text"] and "quiet=0" in c["text"]]
                    else:
                        matches = [c for c in candidates if "(" in signature and signature in c["text"]]
                elif len(answers) > 2:
                    # Each fragment must be present, in source order, for a complete answer.
                    matches = [next(c for c in candidates if phrase in " ".join(c["text"].split()))
                               for phrase in answers[1:]]
                    if len({c["parent_id"] for c in matches}) != 1 or any(
                            a["parent_end"] != b["parent_start"] for a, b in zip(matches, matches[1:])):
                        raise DataError(f"Các đoạn không liên tiếp cho {api}")
                else:
                    matches = [c for c in candidates if answers[1] in " ".join(c["text"].split())]
                if not matches:
                    raise DataError(f"Thiếu đoạn chứng minh {api} {v}")
                urls.append(matches[0]["url"])
                if not pair and len(answers) > 2:
                    groups.extend([[c["chunk_id"]] for c in matches])
                else:
                    groups.append([c["chunk_id"] for c in matches])
                mappings.append(dict(claim=(v + " — " if pair else "") + answers[i],
                                     sources=[{k: c[k] for k in FIELDS} for c in matches]))
        rows.append(dict(question_id=f"p1_{number:02}", question=question, requested_versions=vs,
                         split="test", group_id="p14_" + family_id, subject=api,
                         wording="policy" if policy else kind, expected_action=kind if policy else "answer",
                         gold_claims=[m["claim"] for m in mappings], claim_sources=mappings,
                         acceptable_evidence_sets=[list(g) for g in product(*groups)] if groups else [],
                         source_urls=urls, rationale=answers[0] if policy else "",
                         review_status="pending_human_review", human_reviewed=False))
    distribution = Counter(r["wording"] for r in rows)
    if len(families) != 48 or distribution != dict(description=16, named_api=10, comparison=12,
                                                    single_312=10):
        raise DataError("Sai cơ cấu đề")
    prior = check_split({c["chunk_id"]: c for c in chunks}, families)
    path = DRAFT / "questions.jsonl"
    if path.exists() and ((DRAFT / "review").exists() or
                          file_hash(path) != read_json(DRAFT / "audit.json")["questions_sha256"]):
        raise DataError("Đề đã xuất phiếu hoặc đã thay đổi. Tạo bản nháp ở thư mục mới.")
    write_jsonl(path, rows)
    _, _, _, evidence, identity = load_review(STDLIB_ROOT, path, "test")
    summary = dict(distribution=distribution, families=len(families), checked_splits=prior,
                   corpus=read_json(STDLIB_ROOT / "snapshot.json")["corpus_version"],
                   questions_sha256=file_hash(path), review_sha256=identity,
                   evidence_sets=sum(len(q["acceptable_evidence_sets"]) for q in rows),
                   chunks=len({i for group in evidence.values() for i in group}))
    write_json(DRAFT / "audit.json", summary)
    preview(rows, evidence, summary)
    print(summary)


if __name__ == "__main__":
    build()
