"""Post-hoc history regression on unchanged source snapshots, with scoped controls."""
import argparse
import copy
import json
import os
from pathlib import Path

from scripts.evaluate.run_version_differences import APIS, CORPUS, FROZEN
from scripts.audit.paths import archived_path
from src.generation import generate
from src.verification import verify
from src.core.common import ROOT, digest, file_hash, load_config, load_environment, read_jsonl, utc_now, write_json
from src.core.pipeline import Pipeline


class FixedContext:
    def __init__(self, evidence, version):
        self.evidence, self.corpus_version = evidence, version

    def search(self, question, versions, mode):
        return copy.deepcopy(self.evidence)


class ControlPipeline(Pipeline):
    def _new(self, *args):
        record = super()._new(*args)
        record.update(synthetic=True, controlled_evidence=True)
        return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    load_environment()
    from src.retrieval.embedding import SentenceEmbedder
    from src.retrieval.retrieve import Retriever
    from src.generation.llm_client import GeminiClient
    config = load_config()
    searcher = Retriever.load(CORPUS, SentenceEmbedder(config), config)
    old_paths = [FROZEN / split / "runs.jsonl" for split in ("dev", "test")]
    previous = {(r["question_id"], r["mode"]): r for p in old_paths for r in read_jsonl(p)}
    questions = [q for split in ("dev", "test") for q in read_jsonl(FROZEN / split / "questions.jsonl")]
    reference = {r["question_id"]: r for r in read_jsonl(ROOT / "data/benchmarks/version_differences_20261127/references.jsonl")}
    protected = {p.relative_to(ROOT).as_posix(): file_hash(p) for p in FROZEN.rglob("*")
                 if p.is_file() and p.name != "answer_reviews.jsonl"}
    protected.update({p.relative_to(ROOT).as_posix(): file_hash(p) for p in (CORPUS / "data").rglob("*") if p.is_file()})
    report = {"created_at": utc_now(), "kind": "post_hoc_history_regression_not_independent_benchmark",
        "human_reviewed": False, "source_corpus": str(CORPUS), "corpus_version": searcher.corpus_version,
        "model_id": os.environ.get("LLM_MODEL", ""), "config": config,
        "source_code": {p: file_hash(ROOT / p) for p in ("src/retrieval/retrieve.py", "src/generation/generate.py", "src/verification/verify.py", "src/core/pipeline.py", "scripts/audit/check_history_answers.py")},
        "prompts": {"generate": generate.prompt_version(), "verify": verify.prompt_version()},
        "old_runs_sha256": {p.relative_to(ROOT).as_posix(): file_hash(p) for p in old_paths},
        "protected_sources": protected, "retrieval": [], "expanded_retrieval": [], "live": [], "controls": []}
    # Seal choices before observing any new model output.
    selected = [q for q in questions if q["event_id"] in APIS]
    plan = {"questions": selected, "controls": ["ordinary_note_only", "missing_history", "claim_exceeds_history_scope"],
            "state": {k: v for k, v in report.items() if k not in ("retrieval", "expanded_retrieval", "live", "controls")}}
    plan["plan_id"] = digest(plan)
    write_json(args.out / "plan.json", plan)
    report["plan_id"] = plan["plan_id"]

    def save():
        write_json(args.out / "summary.json", report)

    for q in questions:
        evidence = searcher.search(q["question"], q["requested_versions"], "B")
        ids = [c["chunk_id"] for c in evidence]
        needed = reference[q["question_id"]]["required_history_candidate_ids"]
        old = previous[q["question_id"], "B"]
        report["retrieval"].append({"question_id": q["question_id"], "ids": ids,
            "before_history_delivered": bool(needed) and set(needed) <= set(old["retrieved_ids"]),
            "history_needed": needed, "history_delivered": bool(needed) and set(needed) <= set(ids),
            "complete_gold_ids": any(set(group) <= set(ids) for group in q["acceptable_evidence_sets"]),
            "before_complete_gold_ids": any(set(group) <= set(old["retrieved_ids"]) for group in q["acceptable_evidence_sets"]),
            "context_tokens": searcher.embedder.token_count(json.dumps(generate.evidence_for_prompt(evidence), ensure_ascii=False))})
        if q["event_id"] in APIS:
            print("source", q["question_id"], "history", [c["chunk_id"] for c in evidence if c["evidence_role"] == "history_note"], flush=True)
    for split in ("dev", "test"):
        for q in read_jsonl(ROOT / ("data/benchmarks/expanded_20261126/" + split + ".jsonl")):
            if q["expected_action"] != "answer":
                continue
            ids = [c["chunk_id"] for c in searcher.search(q["question"], q["requested_versions"], "B")]
            report["expanded_retrieval"].append({"question_id": q["question_id"], "complete_gold_ids": any(
                set(group) <= set(ids) for group in q["acceptable_evidence_sets"])})
    save()
    if args.live:
        pipe = Pipeline(searcher, lambda: GeminiClient(config), config, log_path=args.out / "trace.jsonl")
        drafts = {}
        try:
            for q in selected:
                b = pipe.run(q["question"], q["requested_versions"], "B", q["question_id"])
                c = pipe.verify_b(b)
                assert c["draft_claims"] == b["draft_claims"] and c["evidence"] == b["evidence"]
                drafts[q["question_id"]] = b
                for r in (b, c):
                    report["live"].append({"question_id": r["question_id"], "mode": r["mode"], "run_id": r["run_id"],
                        "status": r["status"], "answer": r["answer"], "claims": r["claims"], "error": r["error"],
                        "retrieved_ids": r["retrieved_ids"], "question_coverage": r.get("question_coverage"),
                        "calls": r["usage"]["calls"] if r["mode"] == "B" else r["incremental_usage"]["calls"]})
                print("live", q["question_id"], b["status"], c["status"], flush=True)
                save()
            # Real source controls, kept separate from the fifteen paired cases.
            for q in selected:
                if q["requested_versions"] != ["3.10"]:
                    continue
                if q["event_id"] == "math.pow":
                    evidence = previous[q["question_id"], "B"]["evidence"]
                    kind, mode = "missing_history", "B"
                else:
                    historical = next(c for c in searcher.chunks if c["chunk_id"] in reference[q["question_id"]]["required_history_candidate_ids"])
                    ordinary = next(c for c in searcher.chunks if c.get("atomic_version_note") is True
                        and c["source_id"] == historical["source_id"] and c["text"] == historical["text"])
                    evidence, kind, mode = [ordinary], "ordinary_note_only", "A"
                control = ControlPipeline(FixedContext(evidence, searcher.corpus_version), pipe._get_client(), config,
                                          log_path=args.out / "control_trace.jsonl")
                r = control.run(q["question"], ["3.10"], mode, "control_" + q["question_id"])
                report["controls"].append({"kind": kind, "question_id": q["question_id"], "run_id": r["run_id"],
                    "status": r["status"], "expected_status": "insufficient_evidence", "error": r["error"],
                    "calls": r["usage"]["calls"], "answer": r["answer"]})
                print("control", kind, q["question_id"], r["status"], flush=True)
                save()
            for api in ("typing.Self", "contextlib.chdir"):
                q = next(q for q in selected if q["event_id"] == api and q["requested_versions"] == ["3.10"])
                control = ControlPipeline(None, pipe._get_client(), config, log_path=args.out / "control_trace.jsonl")
                b = control._new(q["question"], ["3.10"], "B", "control_scope_" + q["question_id"])
                history = next(c for c in searcher.chunks if c["chunk_id"] in reference[q["question_id"]]["required_history_candidate_ids"])
                text = (api + " đã có sẵn và sử dụng được trong thư viện chuẩn Python 3.10.")
                claims = [{"claim_id": "c1", "text": text, "applies_to": ["3.10"], "evidence_ids": [history["chunk_id"]]}]
                b.update(status="answer", corpus_version=searcher.corpus_version, evidence=[history],
                         retrieved_ids=[history["chunk_id"]], draft_claims=claims, claims=claims,
                         answer=generate.render_answer(claims), citations=generate.citations_for(claims, [history]))
                r = control.verify_b(b)
                report["controls"].append({"kind": "claim_exceeds_history_scope", "question_id": q["question_id"],
                    "run_id": r["run_id"], "status": r["status"], "expected_status": "insufficient_evidence",
                    "error": r["error"], "verification": r["verification"], "question_coverage": r.get("question_coverage"),
                    "calls": r["incremental_usage"]["calls"]})
                print("control", "claim_exceeds_history_scope", q["question_id"], r["status"], flush=True)
                save()
        finally:
            pipe.close()
    if any(file_hash(archived_path(p)) != h for p, h in protected.items()):
        raise ValueError("Source snapshot or frozen experiment changed")
    report["protected_sources_unchanged"] = True
    save()


if __name__ == "__main__":
    main()
