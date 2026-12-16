"""Compare two B system prompts on the same sealed questions and evidence."""
import argparse
import ast
from collections import Counter
from pathlib import Path
import re
from types import SimpleNamespace

from scripts.evaluate.compare_verifiers import _git
from scripts.evaluate.verifier_cases import read_suite
from src.generation import generate
from src.verification.claim_scope import ISO_SCOPE_CONCLUSION, NO_EXCEPTIONS, QUALIFIED_ISO_DEFINITION
from src.core.common import DataError, add_usage, digest, empty_usage, file_hash, load_environment, write_json
from src.verification.evidence import chunk_body, contiguous_passages
from src.generation.llm_client import GeminiClient
from src.core.pipeline import Pipeline
from src.core.version_policy import eligible, prepare, validate_chunk


EXCEPTION_MARKER = re.compile(r"ngoại lệ|ngoại trừ|\btrừ\b|\bexcept(?:ions?)?\b", re.IGNORECASE)


def baseline_system(ref):
    commit = _git("rev-parse", "--verify", "--end-of-options", ref + "^{commit}").decode("ascii").strip()
    try:
        source = _git("show", commit + ":src/generation/generate.py")
    except DataError:
        source = _git("show", commit + ":src/generate.py")
    tree = ast.parse(source)
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "SYSTEM" for t in node.targets):
            if isinstance(node.value, ast.Constant) and isinstance(node.value.value, str) and node.value.value.strip():
                return commit, node.value.value
    raise DataError("Không tìm thấy prompt SYSTEM dạng chuỗi trong src/generation/generate.py tại mốc Git")


def validate_case(case):
    question_id = case["question_id"]
    versions = case["requested_versions"]
    request = prepare(case["question"], versions, "B")
    if request["status"] != "ready" or request["versions"] != versions:
        raise DataError("Câu hỏi hoặc phiên bản không hợp lệ: " + question_id)
    evidence = {}
    for source in case["evidence"]:
        validate_chunk(source)
        cid = source["chunk_id"]
        if cid in evidence or not any(eligible(source, version) for version in versions):
            raise DataError("Nguồn trùng hoặc không áp dụng: " + question_id)
        evidence[cid] = source
    definitions = case.get("scope_definition_ids", [])
    if not evidence or not set(definitions) <= evidence.keys():
        raise DataError("Thiếu đoạn nguồn đã khóa: " + question_id)
    if any(not QUALIFIED_ISO_DEFINITION.search(chunk_body(evidence[cid])) for cid in definitions):
        raise DataError("ID yêu cầu không trỏ tới định nghĩa phạm vi ISO có ngoại lệ: " + question_id)
    for group in case.get("continuation_citations", []):
        version, ids = group["version"], group["evidence_ids"]
        if version not in versions or len(ids) < 2 or len(set(ids)) != len(ids) or not set(ids) <= evidence.keys():
            raise DataError("Bộ ID đoạn nối không hợp lệ: " + question_id)
        docs = [evidence[cid] for cid in ids]
        if (any(not eligible(doc, version) for doc in docs)
                or len(list(contiguous_passages(docs))) != 1):
            raise DataError("Các đoạn nguồn không nối liền cho phiên bản được yêu cầu: " + question_id)


def _cites_continuations(claims, groups):
    if not groups:
        return None
    return all(any(
        group["version"] in claim["applies_to"] and set(group["evidence_ids"]) <= set(claim["evidence_ids"])
        for claim in claims
    ) for group in groups)


def outcome(record, definition_ids, continuation_citations=(), *, model_claims=None):
    claims = record["claims"]
    definitions = set(definition_ids)
    conclusion_claims = [claim for claim in claims if ISO_SCOPE_CONCLUSION.search(claim["text"])]
    scope_with_citation = [claim for claim in conclusion_claims if definitions.intersection(claim["evidence_ids"])]
    scope_versions = {version for claim in scope_with_citation for version in claim["applies_to"]}
    has_qualification = any(
        scope_versions.intersection(claim["applies_to"]) and definitions.intersection(claim["evidence_ids"])
        and EXCEPTION_MARKER.search(NO_EXCEPTIONS.sub(" ", claim["text"]))
        for claim in claims
    )
    return {"run_id": record["run_id"], "status": record["status"], "error": record["error"],
            "citations": sorted({cid for claim in claims for cid in claim["evidence_ids"]}),
            "model_citations": (sorted({cid for claim in model_claims for cid in claim["evidence_ids"]})
                                if model_claims is not None else None),
            "scope_conclusion": bool(conclusion_claims) if definitions else None,
            "definition_cited": any(definitions.intersection(claim["evidence_ids"]) for claim in claims)
                if definitions else None,
            "scope_conclusion_cites_definition": bool(scope_with_citation) if definitions else None,
            "scope_with_exception_marker": has_qualification if definitions else None,
            "continuations_cited": _cites_continuations(claims if model_claims is None else model_claims,
                                                        continuation_citations),
            "continuations_after_completion": _cites_continuations(claims, continuation_citations),
            "usage": record["usage"]}


def summarize(rows, side):
    results = [row[side] for row in rows]
    scope_results = [result for result in results if result["scope_conclusion"] is not None]
    continuation_results = [result for result in results
                            if result["continuations_cited"] is not None]
    usage = empty_usage()
    for result in results:
        usage = add_usage(usage, result["usage"])
    return {"statuses": dict(Counter(result["status"] for result in results)),
            "api_errors": sum((result["error"] or {}).get("type") == "LLMError" for result in results),
            "scope_cases": len(scope_results),
            "continuation_cases": len(continuation_results),
            "continuations_cited": sum(result["continuations_cited"] for result in continuation_results),
            "continuations_after_completion": sum(result["continuations_after_completion"]
                                                  for result in continuation_results),
            **{field: sum(result[field] is True for result in scope_results)
               for field in ("scope_conclusion", "definition_cited", "scope_conclusion_cites_definition",
                             "scope_with_exception_marker")},
            "usage": usage}


def compare(args):
    input_hash = file_hash(args.cases)
    suite = read_suite(args.cases)
    if suite.get("kind") != "frozen_generation_evidence":
        raise DataError("Đầu vào phải là bộ nguồn dành cho so sánh prompt B")
    cases = suite["cases"]
    ids = {case["question_id"] for case in cases}
    selected = set(args.question_id or ())
    if not ids or len(ids) != len(cases) or selected - ids:
        raise DataError("Tập rỗng, mã ca trùng hoặc mã ca yêu cầu không có trong bộ nguồn")
    cases = [case for case in cases if not selected or case["question_id"] in selected]
    for case in cases:
        validate_case(case)
    commit, old_system = baseline_system(args.baseline_ref)
    candidate_path = getattr(args, "candidate_system", None)
    candidate = candidate_path.read_text(encoding="utf-8") if candidate_path else generate.SYSTEM
    if not candidate.strip():
        raise DataError("Prompt ứng viên rỗng")
    prompts = {"baseline": old_system, "candidate": candidate}
    identities = {
        case["question_id"]: {
            "payload_sha256": digest(generate.payload_for(case["question"], case["requested_versions"], case["evidence"])),
            "schema_sha256": digest(generate.schema_for(case["evidence"], case["requested_versions"])),
            "evidence_ids": [source["chunk_id"] for source in case["evidence"]],
            "scope_definition_ids": case.get("scope_definition_ids", []),
            "continuation_citations": case.get("continuation_citations", []),
        }
        for case in cases
    }
    plan = {"suite_id": suite["suite_id"], "cases_sha256": input_hash, "baseline_commit": commit,
            "corpus_version": suite["corpus_version"], "config_sha256": digest(suite["config"]),
            "prompt_versions": {name: generate.prompt_version(system) for name, system in prompts.items()},
            "cases": identities, "max_generation_steps_before_transport_retries": 2 * len(cases)}
    args.out.mkdir(parents=True, exist_ok=False)
    write_json(args.out / "plan.json", plan)
    if not args.live:
        return plan
    load_environment()
    config = suite["config"]
    client = GeminiClient(config)
    rows = []
    try:
        for index, case in enumerate(cases):
            question_id = case["question_id"]
            retriever = SimpleNamespace(corpus_version=suite["corpus_version"], search=lambda *_: case["evidence"])
            order = tuple(prompts) if index % 2 == 0 else tuple(reversed(prompts))
            row = {"question_id": question_id, "execution_order": list(order)}
            for name in order:
                pipeline = Pipeline(retriever, client, config, log_path=args.out / (name + ".jsonl"),
                                    generation_system=prompts[name])
                record = pipeline.run(case["question"], case["requested_versions"], "B", question_id)
                if (record["error"] or {}).get("type") == "LogError":
                    raise DataError("Không ghi được trace: " + name)
                calls = record["llm_calls"]
                identity = identities[question_id]
                if (record["evidence"] != case["evidence"] or len(calls) != 1
                        or calls[0]["purpose"] != "generate" or calls[0]["system"] != prompts[name]
                        or digest(calls[0]["payload"]) != identity["payload_sha256"]
                        or calls[0]["schema_sha256"] != identity["schema_sha256"]):
                    raise DataError("Đầu vào B không khớp bộ nguồn đã khóa: " + question_id)
                model_claims = None
                if identity["continuation_citations"] and record["status"] == "answer":
                    model_claims = generate.validate_draft(calls[0]["response"], case["evidence"],
                                                           case["requested_versions"])["claims"]
                row[name] = outcome(record, identity["scope_definition_ids"], identity["continuation_citations"],
                                    model_claims=model_claims)
            rows.append(row)
            print(question_id, row["baseline"]["status"], row["candidate"]["status"], flush=True)
        if file_hash(args.cases) != input_hash:
            raise DataError("Bộ nguồn đã đổi trong khi so sánh")
        summary = {"plan_sha256": file_hash(args.out / "plan.json"), "comparison_model": client.model_id,
                   "metrics": {side: summarize(rows, side) for side in prompts}, "rows": rows}
        write_json(args.out / "summary.json", summary)
        return summary
    finally:
        client.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", required=True, type=Path, help="Bộ câu hỏi và nguồn đã khóa")
    parser.add_argument("--baseline-ref", required=True, help="Mốc Git cục bộ chứa prompt B cũ")
    parser.add_argument("--candidate-system", type=Path, help="Tệp UTF-8 chứa toàn bộ prompt ứng viên")
    parser.add_argument("--out", required=True, type=Path, help="Thư mục kết quả mới")
    parser.add_argument("--question-id", action="append", help="Chọn một ca, có thể lặp đối số")
    parser.add_argument("--live", action="store_true", help="Gọi Gemini. Mặc định chỉ tạo plan.json.")
    try:
        compare(parser.parse_args())
    except (DataError, OSError) as error:
        parser.exit(1, str(error) + "\n")


if __name__ == "__main__":
    main()
