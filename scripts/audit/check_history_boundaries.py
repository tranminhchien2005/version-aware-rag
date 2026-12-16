"""Check C's version rules against unfiltered A control replies; no real B draft is fabricated."""
import argparse
import copy
from pathlib import Path
import uuid

from scripts.audit.check_history_answers import ControlPipeline
from src.verification import verify
from src.core.common import (ROOT, digest, file_hash, load_config, load_environment,
                        read_json, read_jsonl, utc_now, write_json)
from src.generation.llm_client import GeminiClient


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    load_environment()
    original = read_json(args.source / "summary.json")
    ids = {r["run_id"] for r in original["controls"] if r["kind"] == "ordinary_note_only"}
    controls = [r for r in read_jsonl(args.source / "control_trace.jsonl") if r["run_id"] in ids]
    plan = {"source_sha256": file_hash(args.source / "control_trace.jsonl"), "source_run_ids": sorted(ids),
        "source_code": {p: file_hash(ROOT / p) for p in ("src/verification/verify.py", "src/core/pipeline.py", "scripts/audit/check_history_boundaries.py")},
        "verifier_prompt": verify.prompt_version(), "expected_status": "insufficient_evidence"}
    plan["plan_id"] = digest(plan)
    write_json(args.out / "plan.json", plan)
    report = {"created_at": utc_now(), "kind": "synthetic_C_boundary_controls_not_answer_accuracy", "plan": plan, "rows": []}
    config = load_config()
    pipe = ControlPipeline(None, lambda: GeminiClient(config), config, log_path=args.out / "trace.jsonl")
    try:
        for original_a in controls:
            b = copy.deepcopy(original_a)
            b.update(mode="B", run_id="synthetic-boundary-" + uuid.uuid4().hex,
                control_origin="Unfiltered A control reply recast as an intentionally invalid synthetic B input",
                source_a_run_id=original_a["run_id"], synthetic=True)
            c = pipe.verify_b(b)
            report["rows"].append({"question_id": original_a["question_id"], "source_a_run_id": original_a["run_id"],
                "a_control_status": original_a["status"], "synthetic_b_run_id": b["run_id"], "c_run_id": c["run_id"],
                "c_status": c["status"], "verification": c["verification"], "question_coverage": c.get("question_coverage"),
                "calls": c["incremental_usage"]["calls"], "error": c["error"]})
            write_json(args.out / "summary.json", report)
            print(original_a["question_id"], c["status"], flush=True)
    finally:
        pipe.close()


if __name__ == "__main__":
    main()
