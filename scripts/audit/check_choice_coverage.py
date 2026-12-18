"""Post-hoc C regression: alternatives, independent requirements and source scope.

Replay exact saved B drafts. Deliberately modified inputs are marked synthetic;
no retrieval, generation, gold edits or new benchmark scores are performed here.
"""
import argparse
import copy
import os
from collections import Counter
from pathlib import Path

from scripts.audit.paths import require_archive_inputs, archived_path
from src.generation import generate
from src.verification import verify
from src.core.common import (ROOT, DataError, digest, file_hash, load_config,
                        load_environment, read_json, read_jsonl, utc_now, write_json)
from src.generation.llm_client import GeminiClient
from src.core.pipeline import Pipeline


INPUTS = {
    "versions": "data/benchmarks/verifier_archive/runs.jsonl",
    "multifact": "results/experiments/runs/multifact_live_network_20261127/trace.jsonl",
    "incomplete": "results/experiments/expanded28_runs_20261126.jsonl",
    "history": "results/experiments/history_answer_fix_runs_20261127.jsonl",
}


def cases_from(records):
    """Seal expected outcomes from saved evidence before observing new C replies."""
    cases = []

    def saved(group, b, expected="answer"):
        cases.append({"case_id": b["question_id"], "group": group,
                      "expected_status": expected, "b": copy.deepcopy(b)})

    sqlite = {b["question_id"].rsplit("_", 1)[-1]: b for b in records["versions"]
              if b["mode"] == "B" and b["question_id"].startswith("diff_sqlite3_threadsafety_")}
    if set(sqlite) != {"310", "311", "compare"}:
        raise DataError("Missing saved SQLite B drafts")
    for b in sqlite.values():
        saved("sqlite_saved", b)
    original = sqlite["310"]

    def control(name, question=None, claims=None, evidence=None, versions=None, expected="insufficient_evidence"):
        b = copy.deepcopy(original)
        b.update(run_id="synthetic-" + name, question_id=name, synthetic=True,
                 control_origin="Saved SQLite B deliberately modified for a C coverage control",
                 source_b_run_id=original["run_id"])
        if question is not None:
            b["question"] = question
        if claims is not None:
            b["draft_claims"] = copy.deepcopy(claims)
        if evidence is not None:
            b["evidence"] = copy.deepcopy(evidence)
        if versions is not None:
            b["requested_versions"] = versions
        b.update(claims=copy.deepcopy(b["draft_claims"]),
                 retrieved_ids=[e["chunk_id"] for e in b["evidence"]],
                 answer=generate.render_answer(b["draft_claims"]),
                 citations=generate.citations_for(b["draft_claims"], b["evidence"]))
        cases.append({"case_id": name, "group": "synthetic_contrast", "expected_status": expected, "b": b})

    control("choice_reversed_310", "Python 3.10: sqlite3.threadsafety được xác định theo cấu hình SQLite hay được đặt cứng bằng 1?", expected="answer")
    control("choice_english_310", "In Python 3.10, is sqlite3.threadsafety hard-coded to 1 or determined by the SQLite library configuration?", expected="answer")
    control("choice_second_branch_311", question=sqlite["311"]["question"],
            claims=[sqlite["311"]["draft_claims"][-1]], evidence=sqlite["311"]["evidence"], versions=["3.11"], expected="answer")
    wrong = copy.deepcopy(original["draft_claims"])
    wrong[0]["text"] = "Trong Python 3.10, sqlite3.threadsafety được xác định động theo cấu hình SQLite thay vì đặt cứng bằng 1."
    control("choice_wrong_branch_310", claims=wrong)
    both = copy.deepcopy(original["draft_claims"])
    both[0]["text"] = "Trong Python 3.10, sqlite3.threadsafety vừa đặt cứng bằng 1 vừa tự thay đổi theo cấu hình SQLite."
    control("choice_false_both_310", claims=both)
    vague = copy.deepcopy(original["draft_claims"])
    vague[0]["text"] = "sqlite3.threadsafety là hằng số nguyên do DB-API yêu cầu để mô tả mức độ an toàn luồng của module."
    control("choice_no_selection_310", claims=vague)
    extended = original["question"] + " Nêu thêm truy vấn SQL kiểm tra chế độ luồng lúc biên dịch của thư viện SQLite."
    control("choice_plus_query_missing", question=extended)
    query_source = next(e for e in original["evidence"] if "pragma_compile_options" in e["text"])
    complete = copy.deepcopy(original["draft_claims"]) + [{"claim_id": "c2", "applies_to": ["3.10"],
        "text": "Có thể kiểm tra tùy chọn luồng lúc biên dịch SQLite bằng truy vấn SELECT * FROM pragma_compile_options WHERE compile_options LIKE 'THREADSAFE=%'.",
        "evidence_ids": [query_source["chunk_id"]]}]
    control("choice_plus_query_complete", question=extended, claims=complete, expected="answer")
    control("choice_explicit_each_missing", question=original["question"] + " Trả lời riêng cả (1) cách đặt thuộc tính và (2) cách kiểm tra THREADSAFE của thư viện SQLite bằng SQL.")
    control("choice_compare_missing_version", question=sqlite["compare"]["question"], versions=["3.10", "3.11"])
    wrong_version = copy.deepcopy(sqlite["311"]["draft_claims"])
    for claim in wrong_version:
        claim["applies_to"] = ["3.10"]
    control("choice_wrong_version_source", claims=wrong_version, evidence=sqlite["311"]["evidence"])

    for b in records["multifact"]:
        if b["mode"] == "B":
            saved("multifact_saved", b)
    incomplete = [b for b in records["incomplete"] if b["mode"] == "B" and "dataclasses_asdict" in b["question_id"]
                  and len(b["requested_versions"]) == 1]
    for b in incomplete:
        saved("asdict_incomplete_saved", b, "insufficient_evidence")
    missing = copy.deepcopy(next(b for b in incomplete if b["requested_versions"] == ["3.11"]))
    missing.update(run_id="synthetic-asdict-enumeration", question_id="asdict_enumeration_with_hay", synthetic=True,
                   source_b_run_id=missing["run_id"],
                   control_origin="Saved incomplete asdict B with an explicit full-list question containing hay")
    missing["question"] = "Python 3.11: dataclasses.asdict đệ quy vào những loại nào: dataclasses, dicts, lists hay tuples? Nêu đầy đủ danh sách và cách xử lý các đối tượng khác."
    cases.append({"case_id": missing["question_id"], "group": "synthetic_contrast", "expected_status": "insufficient_evidence", "b": missing})
    partial = copy.deepcopy(next(b for b in records["multifact"]
                                if b["mode"] == "B" and b["question_id"] == "expanded_dataclasses_asdict_311"))
    partial.update(source_b_run_id=partial["run_id"], run_id="synthetic-asdict-other-objects",
                   question_id="asdict_missing_other_objects", synthetic=True,
                   control_origin="Saved complete asdict B with the independent deepcopy answer deliberately removed")
    partial["draft_claims"] = [c for c in partial["draft_claims"] if "deepcopy" not in c["text"]]
    partial.update(claims=copy.deepcopy(partial["draft_claims"]), answer=generate.render_answer(partial["draft_claims"]),
                   citations=generate.citations_for(partial["draft_claims"], partial["evidence"]))
    cases.append({"case_id": partial["question_id"], "group": "synthetic_contrast", "expected_status": "insufficient_evidence", "b": partial})
    for b in records["history"]:
        if b["mode"] == "B" and b["requested_versions"] == ["3.10"]:
            saved("history_310_saved", b)
    if len(cases) != 32 or any(c["b"]["status"] != "answer" for c in cases):
        raise DataError("Unexpected regression input set")
    return cases


class BaselinePipeline(Pipeline):
    """Use a recorded previous system prompt and identify it truthfully in trace."""
    def __init__(self, *args, baseline_system, baseline_prompt, **kwargs):
        super().__init__(*args, **kwargs)
        self.baseline_system, self.baseline_prompt = baseline_system, baseline_prompt

    def _call(self, record, purpose, system, payload, schema):
        if purpose != "verify":
            raise DataError("This replay may only call the verifier")
        record["prompt_versions"]["verify"] = self.baseline_prompt
        record["verifier_replay_variant"] = "recorded_previous_system_prompt"
        return super()._call(record, purpose, self.baseline_system, payload, schema)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--case-id", action="append", help="Replay only these planned cases (repeatable)")
    parser.add_argument("--skip-baseline", action="store_true", help="Reuse earlier baseline observations without new old-prompt calls")
    args = parser.parse_args()
    require_archive_inputs(parser, *INPUTS.values(), "results/audits/history_answer_fix_20261127.json")
    args.out.mkdir(parents=True, exist_ok=False)
    load_environment()
    records = {key: read_jsonl(ROOT / path) for key, path in INPUTS.items()}
    cases = cases_from(records)
    if args.case_id:
        selected = set(args.case_id)
        cases = [case for case in cases if case["case_id"] in selected]
        if {case["case_id"] for case in cases} != selected:
            raise DataError("Unknown selected case ID")
    config = load_config()
    if any(c["b"]["config"] != config for c in cases):
        raise DataError("Saved config differs from current config")
    baseline_c = next(r for r in records["history"] if r["mode"] == "C")
    baseline_system = next(call["system"] for call in baseline_c["llm_calls"] if call["purpose"] == "verify")
    baseline_prompt = baseline_c["prompt_versions"]["verify"]
    if digest({"system": baseline_system, "schema": verify.SCHEMA, "coverage_rules": "source_recursion_lists_v1"}) != baseline_prompt:
        raise DataError("Baseline prompt/schema does not match recorded signature")
    protected = dict(read_json(ROOT / "results/audits/history_answer_fix_20261127.json")["protected_sources"])
    protected.update({path: file_hash(ROOT / path) for path in INPUTS.values()})
    old = {r["question_id"]: r for r in records["versions"] if r["mode"] == "C"}
    baseline_ids = set() if args.skip_baseline else {"diff_sqlite3_threadsafety_310", "choice_reversed_310", "choice_english_310"}
    plan = {"created_at": utc_now(), "kind": "post_hoc_choice_coverage_regression_not_independent_benchmark",
        "human_reviewed": False, "config": config, "model_id": os.environ.get("LLM_MODEL", ""),
        "source_code": {p: file_hash(ROOT / p) for p in ("src/verification/verify.py", "src/core/pipeline.py", "scripts/audit/check_choice_coverage.py")},
        "protected_sources": protected, "verifier_prompt": verify.prompt_version(),
        "previous_verifier_prompt": baseline_prompt, "previous_verifier_system": baseline_system,
        "baseline_case_ids": sorted(baseline_ids), "cases": cases,
        "limitations": ["One development run; automated source checks, no independent human scoring.",
                        "C reuses saved B drafts; no new B generation or retrieval is measured.",
                        "Modified controls remain synthetic; ordinary saved drafts remain real records."]}
    plan["plan_id"] = digest(plan)
    write_json(args.out / "plan.json", plan)
    report = {"created_at": utc_now(), "plan_id": plan["plan_id"], "rows": [], "baseline_rows": []}
    write_json(args.out / "summary.json", report)
    if not args.live:
        print("Prepared", len(cases), "cases", flush=True)
        return
    model = os.environ.get("LLM_MODEL", "").strip()
    if any(b["llm_calls"][0].get("requested_model_id") != model for b in [c["b"] for c in cases]):
        raise DataError("Model differs from saved generation")
    pipe = Pipeline(None, lambda: GeminiClient(config), config, log_path=args.out / "trace.jsonl")
    baseline = BaselinePipeline(None, pipe._get_client(), config, log_path=args.out / "baseline_trace.jsonl",
                                baseline_system=baseline_system, baseline_prompt=baseline_prompt)
    try:
        for c in cases:
            b = c["b"]
            before = digest(b)
            variants = [("rows", pipe)]
            if c["case_id"] in baseline_ids:
                variants.insert(0, ("baseline_rows", baseline))
            for table, pipeline in variants:
                result = pipeline.verify_b(b)
                if (digest(b) != before or result["draft_claims"] != b["draft_claims"]
                        or result["evidence"] != b["evidence"] or result["question"] != b["question"]
                        or result["paired_b_run_id"] != b["run_id"]):
                    raise DataError("C did not preserve exact B input")
                report[table].append({"case_id": c["case_id"], "group": c["group"], "synthetic": b["synthetic"],
                    "expected_status": c["expected_status"], "status": result["status"],
                    "passed": result["status"] == c["expected_status"], "b_run_id": b["run_id"],
                    "c_run_id": result["run_id"], "verification": result["verification"],
                    "question_coverage": result.get("question_coverage"), "error": result["error"],
                    "calls": result["incremental_usage"]["calls"],
                    "original_c_status": old.get(b["question_id"], {}).get("status")})
                write_json(args.out / "summary.json", report)
                print(table, c["case_id"], result["status"], flush=True)
    finally:
        pipe.close()
    report.update(total=len(report["rows"]), passed=sum(r["passed"] for r in report["rows"]),
                  statuses=dict(Counter(r["status"] for r in report["rows"])),
                  physical_calls=sum(r["calls"] for table in ("rows", "baseline_rows") for r in report[table]),
                  final_errors=sum(r["status"] == "error" for table in ("rows", "baseline_rows") for r in report[table]),
                  protected_sources_unchanged=all(file_hash(archived_path(p)) == h for p, h in protected.items()))
    write_json(args.out / "summary.json", report)
    if not report["protected_sources_unchanged"]:
        raise DataError("Protected input changed")


if __name__ == "__main__":
    main()
