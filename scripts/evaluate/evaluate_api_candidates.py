"""Offline API-level recall for single-version discovery queries."""
import argparse
from pathlib import Path

from src.retrieval.api_candidates import APICandidates, fuse
from src.core.common import ROOT, DataError, file_hash, load_config, read_jsonl, write_json
from src.retrieval.query_terms import VI_CONTIGUOUS
from src.core.runtime import make_retriever
from src.retrieval.semantic_api import SemanticAPI


LIMITS = (5, 20, 64)
DATA = ROOT / "data/benchmarks/p1_candidates_20261214"
SETS = {"dev": DATA / "questions.jsonl",
        "transfer": ROOT / "data/benchmarks/p1_discovery/test.jsonl",
        "families": ROOT / "data/benchmarks/p1_discovery_families/questions.jsonl",
        "new": ROOT / "data/benchmarks/p1_transfer_20261213/questions.jsonl"}


def measure(rt, engine, q):
    if len(q["requested_versions"]) != 1 or len(q["source_urls"]) != 1:
        raise DataError("Cần câu có một phiên bản và một URL đích.")
    version = q["requested_versions"][0]
    rankings = engine.rank(q["question"], version)
    evidence = rt.search(q["question"], [version], "B")
    # Only scoring sees the reference URL and evidence labels.
    target = q["source_urls"][0]
    ids = {c["chunk_id"] for c in evidence}
    return dict(question_id=q["question_id"], wording=q["wording"],
                ranks={k: urls.index(target) + 1 if target in urls else None for k, urls in rankings.items()},
                delivered=any(c["url"] == target for c in evidence),
                complete=any(set(group) <= ids for group in q["acceptable_evidence_sets"]),
                candidates=rankings)


def summarize(rows):
    return {method: {str(k): sum(r["ranks"][method] is not None and r["ranks"][method] <= k
                                for r in rows) for k in LIMITS} for method in rows[0]["ranks"]}


def main():
    import torch
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=ROOT / "results/experiments/runs/p1_candidates_20261214")
    parser.add_argument("--include-transfer", action="store_true")
    args = parser.parse_args()
    torch.set_num_threads(4)
    paths = SETS if args.include_transfer else {"dev": SETS["dev"]}
    hashes = {key: file_hash(path) for key, path in paths.items()}
    config = dict(load_config(), retrieval_query_expansion=VI_CONTIGUOUS)
    rt = make_retriever(config)
    semantic = SemanticAPI(ROOT, rt.chunks, rt.fact_index.sections)
    engine = APICandidates(rt, semantic)
    for name, path in paths.items():
        rows = [measure(rt, engine, q) for q in read_jsonl(path)]
        if file_hash(path) != hashes[name]:
            raise DataError("Bộ câu hỏi thay đổi trong lúc đo.")
        summary = {key: summarize([r for r in rows if key == "all" or r["wording"] == key])
                   for key in ("all", "accented", "ascii")}
        write_json(args.out_dir / (name + ".json"),
                   dict(questions_sha256=hashes[name], corpus_version=rt.corpus_version, config=config,
                        semantic_api=semantic.identity, summary=summary, rows=rows))
        print(name, summary["all"], flush=True)


if __name__ == "__main__":
    main()
