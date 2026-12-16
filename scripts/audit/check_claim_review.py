"""Offline C regression probes on local passages. The fake judge always approves."""
from copy import deepcopy
from pathlib import Path

from src.core.common import empty_usage, file_hash, load_config, read_jsonl, write_json
from src.generation.llm_client import LLMReply
from src.core.pipeline import Pipeline


CASES = {
    "split": [
        ("math.gcd", "nếu có đối số khác không thì trả ước chung dương lớn nhất."),
        ("itertools.groupby", "khi không chỉ định key thì giữ nguyên phần tử làm khóa."),
        ("collections.ChainMap", "nếu không có ánh xạ nào thì cung cấp một từ điển rỗng."),
    ],
    "version": [
        ("random.choice", "trả một phần tử ngẫu nhiên của dãy không rỗng."),
        ("os.getcwd", "trả chuỗi biểu diễn thư mục làm việc hiện tại."),
        ("pathlib.Path.is_dir", "trả True cho đường dẫn trỏ đến thư mục."),
    ],
    "comparison": [
        ("shutil.copyfile", "sao chép nội dung tệp mà không sao chép siêu dữ liệu."),
        ("statistics.mean", "trả trung bình cộng của dữ liệu."),
        ("re.escape", "thêm ký tự thoát cho ký tự đặc biệt trong mẫu."),
    ],
    "unrelated": [
        ("bisect.bisect_left", "tìm vị trí chèn để duy trì thứ tự."),
        ("datetime.date.today", "trả ngày hiện tại theo giờ địa phương."),
        ("functools.reduce", "áp dụng tích lũy một hàm hai đối số."),
    ],
}


class ApprovingJudge:
    def complete(self, system, payload, schema, purpose):
        assert purpose == "verify"
        rows = [dict(claim_id=c["claim_id"], label="supported", evidence_ids=c["evidence_ids"],
                     reason="Phản hồi giả lập luôn đồng ý.") for c in payload["claims"]]
        return LLMReply(dict(verdicts=rows, question_coverage=dict(complete=True, reason="Giả lập.")),
                        empty_usage(), "offline_fixture")


def run(chunks):
    by_api = {}
    for c in chunks:
        if c.get("parent_start") is not None and c["evidence_role"] == "ordinary" and not c.get("atomic_version_note"):
            by_api.setdefault((c["url"].partition("#")[2], c["source_version"]), []).append(c)
    pipeline = Pipeline(None, ApprovingJudge(), load_config())
    results = []
    for kind, cases in CASES.items():
        for api, statement in cases:
            versions = ["3.10", "3.11"] if kind == "comparison" else ["3.11"]
            sources = {v: sorted(by_api[api, v], key=lambda c: c["parent_start"])[:2 if kind == "split" else 1]
                       for v in ("3.10", "3.11")}
            other = by_api["os.getcwd", "3.11"][0]
            evidence = sources["3.11"] + (sources["3.10"] if kind in ("version", "comparison") else [])
            if kind == "unrelated":
                evidence.append(other)
            ids = [c["chunk_id"] for c in evidence]
            for faulty in (False, True):
                claims = [dict(claim_id=f"c{i}", text=f"{api} {statement}", applies_to=[v],
                               evidence_ids=[c["chunk_id"] for c in sources[v]]) for i, v in enumerate(versions, 1)]
                if faulty:
                    if kind == "split":
                        claims[0]["evidence_ids"].pop()
                    elif kind == "comparison":
                        claims.pop()
                    else:
                        claims[0]["evidence_ids"] = [ids[-1]]
                question = f"{api} hoạt động thế nào trong Python {' và '.join(versions)}?"
                b = pipeline._new(question, versions, "B", None)
                b.update(draft_claims=claims, evidence=evidence, retrieved_ids=ids, synthetic=True)
                pipeline._set_answer(b, claims)
                original = deepcopy(b)
                c = pipeline.verify_b(b)
                assert b == original and c["draft_claims"] == claims and c["evidence"] == evidence
                assert c["status"] != "error", c.get("error")
                for verdict in c["verification"]:
                    assert set(verdict["evidence_ids"] + verdict.get("missing_evidence_ids", [])) <= set(ids)
                results.append(dict(api=api, kind=kind, faulty=faulty, status=c["status"],
                                    input_ids=ids, claims=claims, verdicts=c["verification"],
                                    coverage=c.get("question_coverage")))
    return results


if __name__ == "__main__":
    path = Path("data/corpus/chunks.jsonl")
    rows = run(read_jsonl(path))
    good = sum(not r["faulty"] and r["status"] == "answer" for r in rows)
    blocked = sum(r["faulty"] and r["status"] == "insufficient_evidence" for r in rows)
    print("kept", good, "blocked", blocked)
    write_json("data/benchmarks/p12_claims_20261215/checks.json", dict(corpus_sha256=file_hash(path),
               synthetic=True, kept=good, blocked=blocked, rows=rows))
    assert good >= 11 and blocked >= 10
    assert all(r["status"] == "insufficient_evidence" for r in rows if r["faulty"] and r["kind"] == "version")
