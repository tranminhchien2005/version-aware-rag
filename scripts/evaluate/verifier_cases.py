"""Load sealed authored drafts and archived B/C cases for verifier comparisons."""
from scripts.audit.paths import archived_path
from src.core.common import ROOT, DataError, digest, empty_usage, file_hash, read_json, read_jsonl
from src.generation.generate import citations_for, render_answer, validate_draft
from src.core.version_policy import eligible, prepare, validate_chunk


def read_suite(path):
    suite = read_json(path)
    identity = suite.get("suite_id")
    if suite.get("format_version") != 1 or identity != digest({k: v for k, v in suite.items() if k != "suite_id"}):
        raise DataError("Mã băm bộ ca kiểm chứng không khớp")
    return suite


def archived_sources(suite):
    paths = {}
    for label in ("runs", "reviews"):
        entry = suite["archive"][label]
        path = archived_path(entry["path"]).resolve()
        if not path.is_relative_to(ROOT) or file_hash(path) != entry["sha256"]:
            raise DataError("Tệp nguồn của bộ hồi quy không khớp: " + label)
        paths["archive_" + label] = path
    return paths


def load_archived_cases(suite, paths):
    records = read_jsonl(paths["archive_runs"])
    reviews = read_jsonl(paths["archive_reviews"])
    by_id = {record["run_id"]: record for record in records}
    reviews_by_id = {review["run_id"]: review for review in reviews}
    if len(by_id) != len(records) or len(reviews_by_id) != len(reviews):
        raise DataError("Trùng mã lượt trong hồ sơ hồi quy")
    drafts, controls = [], {}
    for case in suite["cases"]:
        question_id = case["question_id"]
        b, c = by_id.get(case["b_run_id"]), by_id.get(case["c_run_id"])
        if (b is None or c is None or b["mode"] != "B" or c["mode"] != "C" or b["status"] != "answer"
                or b["question_id"] != question_id or question_id in controls
                or c["paired_b_run_id"] != b["run_id"]):
            raise DataError("Không tìm thấy cặp B/C gốc: " + question_id)
        fields = ("question_id", "question", "requested_versions", "repetition", "draft_claims", "evidence")
        if any(b.get(field) != c.get(field) for field in fields):
            raise DataError("Cặp B/C gốc khác bản nháp hoặc nguồn: " + question_id)
        review = reviews_by_id.get(b["run_id"], {})
        archived_review = reviews_by_id.get(c["run_id"], {})
        supported = review.get("content_correct_complete") is True and review.get("citation_bound_complete") is True
        expected = "answer" if supported else "insufficient_evidence"
        if (review.get("record_sha256") != digest(b)
                or archived_review.get("record_sha256") != digest(c)
                or case["expected_c_status"] != expected
                or c["status"] not in ("answer", "insufficient_evidence")
                or c["status"] == case["expected_c_status"]):
            raise DataError("Nhãn hồi quy hoặc phiếu đối chiếu không khớp: " + question_id)
        drafts.append(b)
        controls[question_id] = {
            "group": case["group"], "expected_c_status": case["expected_c_status"],
            "rationale": review["rationale"], "review_status": review["review_status"],
            "historical_c_run_id": c["run_id"], "historical_c_status": c["status"],
            "historical_verifier_prompt": c["prompt_versions"]["verify"],
        }
    if not drafts:
        raise DataError("Bộ hồi quy rỗng")
    return drafts, controls


def load_cases(path):
    suite = read_suite(path)
    identity = suite["suite_id"]
    config = suite["config"]
    sources = {}
    for source in suite["sources"]:
        validate_chunk(source)
        source_id = source["chunk_id"]
        if source_id in sources:
            raise DataError("Trùng mã đoạn nguồn: " + source_id)
        sources[source_id] = source
    drafts, controls = [], {}
    for case in suite["cases"]:
        case_id = case["question_id"]
        if not case_id or case_id in controls or case["expected_c_status"] not in ("answer", "insufficient_evidence"):
            raise DataError("Mã ca trùng hoặc kỳ vọng không hợp lệ: " + case_id)
        question, versions = case["question"], case["requested_versions"]
        request = prepare(question, versions, "B")
        if request["status"] != "ready" or request["versions"] != versions:
            raise DataError("Câu hỏi hoặc phiên bản không hợp lệ: " + case_id)
        validated = validate_draft(case["draft"], list(sources.values()), versions)
        claims = validated["claims"]
        if len(claims) != 1 or set(claims[0]["applies_to"]) != set(versions):
            raise DataError("Ca phải có một nhận định phủ đủ phiên bản: " + case_id)
        source_ids = claims[0]["evidence_ids"]
        evidence = [sources[eid] for eid in source_ids]
        if (any(not any(eligible(source, version) for source in evidence) for version in versions)
                or any(not any(eligible(source, version) for version in versions) for source in evidence)):
            raise DataError("Nguồn không khớp phiên bản được hỏi: " + case_id)
        drafts.append({
            "run_id": digest({"suite_id": identity, "case_id": case_id}), "created_at": suite["frozen_at"],
            "question_id": case_id, "question": question, "requested_versions": versions,
            "repetition": 1, "mode": "B", "status": "answer", "synthetic": True,
            "config": config, "config_version": digest(config), "corpus_version": suite["corpus_version"],
            "answer": render_answer(claims), "draft_claims": claims, "claims": claims,
            "evidence": evidence, "retrieved_ids": source_ids, "citations": citations_for(claims, evidence),
            "verification": [], "llm_calls": [], "prompt_versions": {}, "latency_ms": 0,
            "stage_ms": {}, "usage": empty_usage(), "error": None,
        })
        controls[case_id] = {key: case[key] for key in ("group", "expected_c_status", "rationale")}
    if not drafts:
        raise DataError("Bộ ca kiểm chứng rỗng")
    return identity, drafts, controls
