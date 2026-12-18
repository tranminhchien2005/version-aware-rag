"""Post-hoc regression on saved questions; never changes the frozen benchmark."""
import argparse
import json
import os
from pathlib import Path

from scripts.audit.paths import require_archive_inputs
from src.generation import generate
from src.verification import verify
from src.core.common import (ROOT, file_hash, load_config, load_environment,
                        read_jsonl, utc_now, write_json)
from src.generation.generate import evidence_for_prompt
from src.core.pipeline import Pipeline


APIS = ("functools_lru_cache", "bisect_bisect_left", "dataclasses_asdict")


def recheck(saved_path, out):
    """Apply current C to exact saved B drafts, including incomplete controls."""
    from src.generation.llm_client import GeminiClient
    config = load_config()
    old_path = ROOT / "results/experiments/expanded28_runs_20261126.jsonl"
    groups = {"new": [r for r in read_jsonl(saved_path) if r["mode"] == "B"],
              "old_asdict": [r for r in read_jsonl(old_path) if r["mode"] == "B" and "dataclasses_asdict" in r["question_id"]]}
    report = {"created_at": utc_now(), "kind": "post_hoc_verifier_regression", "human_reviewed": False,
              "source_sha256": file_hash(saved_path), "old_source_sha256": file_hash(old_path),
              "verifier_prompt": verify.prompt_version(), "rows": [],
              "source_hashes": {name: file_hash(ROOT / name) for name in
                                ("src/retrieval/retrieve.py", "src/verification/evidence.py", "src/generation/generate.py", "src/verification/verify.py", "src/core/pipeline.py")}}
    pipe = Pipeline(None, lambda: GeminiClient(config), config, log_path=out / "trace.jsonl")
    try:
        for group, drafts in groups.items():
            for b in drafts:
                model = b["llm_calls"][0].get("requested_model_id")
                if model and model != os.environ.get("LLM_MODEL", "").strip():
                    raise ValueError("Model differs from saved generation")
                c = pipe.verify_b(b)
                assert c["draft_claims"] == b["draft_claims"] and c["evidence"] == b["evidence"]
                report["rows"].append({"group": group, "question_id": b["question_id"],
                    "b_run_id": b["run_id"], "c_run_id": c["run_id"], "status": c["status"],
                    "question_coverage": c.get("question_coverage"), "verification": c["verification"],
                    "additional_calls": c["incremental_usage"]["calls"], "error": c["error"]})
                print(group, b["question_id"], c["status"], c.get("question_coverage"), flush=True)
                write_json(out / "summary.json", report)
    finally:
        pipe.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--live", action="store_true", help="Run new A/B/C drafts and recheck saved asdict B")
    action.add_argument("--recheck-from", type=Path, help="Recheck exact saved B drafts without generation or retrieval")
    args = parser.parse_args()
    require_archive_inputs(parser, "results/experiments/expanded28_runs_20261126.jsonl")
    args.out.mkdir(parents=True, exist_ok=False)
    load_environment()
    if args.recheck_from:
        recheck(args.recheck_from, args.out)
        return
    from src.retrieval.embedding import SentenceEmbedder
    from src.retrieval.retrieve import Retriever

    config = load_config()
    retriever = Retriever.load(ROOT, SentenceEmbedder(config), config)
    questions = read_jsonl(ROOT / "data/benchmarks/expanded_20261126/dev.jsonl") + read_jsonl(ROOT / "data/benchmarks/expanded_20261126/test.jsonl")
    old_path = ROOT / "results/experiments/expanded28_runs_20261126.jsonl"
    old = {(r["question_id"], r["mode"]): r for r in read_jsonl(old_path)}
    rows = []
    for q in questions:
        if q["expected_action"] != "answer":
            continue
        for mode in "AB":
            evidence = retriever.search(q["question"], q["requested_versions"], mode)
            ids = [c["chunk_id"] for c in evidence]
            previous = old.get((q["question_id"], mode))
            hit = lambda selected: any(set(group) <= set(selected) for group in q["acceptable_evidence_sets"])
            rows.append({"question_id": q["question_id"], "mode": mode, "ids": ids,
                         "complete_gold_ids": hit(ids),
                         "previous_complete_gold_ids": hit(previous["retrieved_ids"]) if previous else None,
                         "context_tokens": retriever.embedder.token_count(json.dumps(evidence_for_prompt(evidence), ensure_ascii=False))})
            if any(api in q["question_id"] for api in APIS):
                print(q["question_id"], mode, "gold", hit(ids), ids, flush=True)
    report = {"created_at": utc_now(), "kind": "post_hoc_development_regression", "human_reviewed": False,
              "corpus_version": retriever.corpus_version, "config": config,
              "source_runs_sha256": file_hash(old_path),
              "source_hashes": {name: file_hash(ROOT / name) for name in ("src/retrieval/retrieve.py", "src/generation/generate.py", "src/verification/verify.py")},
              "prompts": {"generate": generate.prompt_version(), "verify": verify.prompt_version()},
              "retrieval": rows, "live": []}
    write_json(args.out / "summary.json", report)
    if not args.live:
        return
    from src.generation.llm_client import GeminiClient
    pipe = Pipeline(retriever, lambda: GeminiClient(config), config, log_path=args.out / "trace.jsonl")
    try:
        for q in questions:
            if not any(api in q["question_id"] for api in APIS):
                continue
            records = pipe.run_paired(q["question"], q["requested_versions"], q["question_id"])
            for r in records:
                report["live"].append({"question_id": q["question_id"], "run_id": r["run_id"], "mode": r["mode"],
                                       "status": r["status"], "answer": r["answer"], "error": r["error"],
                                       "question_coverage": r.get("question_coverage")})
                print(q["question_id"], r["mode"], r["status"], r.get("question_coverage"), flush=True)
            write_json(args.out / "summary.json", report)
        report["saved_asdict_recheck"] = []
        for (qid, mode), b in old.items():
            if "dataclasses_asdict" not in qid or mode != "B":
                continue
            c = pipe.verify_b(b)
            report["saved_asdict_recheck"].append({"question_id": qid, "b_run_id": b["run_id"], "c_run_id": c["run_id"],
                                                    "status": c["status"], "verification": c["verification"],
                                                    "question_coverage": c.get("question_coverage"), "error": c["error"]})
            print("saved", qid, c["status"], c.get("question_coverage"), flush=True)
            write_json(args.out / "summary.json", report)
    finally:
        pipe.close()


if __name__ == "__main__":
    main()
