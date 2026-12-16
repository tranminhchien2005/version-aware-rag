"""Compare saved offline retrieval profiles on identical questions and evidence labels."""
import argparse
from math import ceil
from pathlib import Path
from statistics import median

from src.core.common import DataError, file_hash, read_json, read_jsonl, write_json
from scripts.evaluate.context_trace import complete_rank


def measure(questions, profile, chunks, mode):
    rows = []
    for q, row in zip(questions, profile["rows"], strict=True):
        if q["question_id"] != row["question_id"]:
            raise DataError("Question order differs")
        if q["expected_action"] != "answer":
            continue
        result = row["modes"][mode]
        ids = result["ranked_ids"]
        limit = "context_tokens_single" if len(q["requested_versions"]) == 1 else "context_tokens_compare"
        if len(ids) != len(set(ids)) or result["tokens"] > profile["config"][limit]:
            raise DataError("Duplicate evidence or token overflow")
        if mode == "B" and any(chunks[k]["source_version"] not in q["requested_versions"] for k in ids):
            raise DataError("Unexpected source version")
        rank = complete_rank(ids, q["acceptable_evidence_sets"])
        if rank != result["first_complete_rank"]:
            raise DataError("Inconsistent evidence rank")
        targets = set(q["source_urls"])
        def url_rank(keys):
            return next((i for i, k in enumerate(keys, 1) if chunks[k]["url"] in targets), None)
        rows.append(dict(id=q["question_id"], group=q["group_id"], wording=q.get("wording"),
                         rank=rank, url_rank=url_rank(ids), sparse_rank=url_rank(result.get("sparse_ids", [])),
                         ms=result["ms"], tokens=result["tokens"]))
    return rows


def summarize(rows):
    times = sorted(r["ms"] for r in rows)
    hits = [r for r in rows if r["rank"]]
    groups = {r["group"] for r in hits}
    misses = {r["group"] for r in rows if not r["rank"]}
    return dict(n=len(rows), hits=len(hits), url_hits=sum(bool(r["url_rank"]) for r in rows),
                groups_any=len(groups), groups_all=len(groups - misses),
                accented=sum(r["wording"] == "accented" for r in hits),
                ascii=sum(r["wording"] == "ascii" for r in hits),
                median_ms=round(median(times)), p95_ms=round(times[ceil(len(times) * .95) - 1]),
                tokens=sum(r["tokens"] for r in rows),
                sparse_top5=sum(0 < (r["sparse_rank"] or 0) <= 5 for r in rows))


def compare(path, profiles, chunks):
    questions = read_jsonl(path)
    if len({p["corpus_version"] for p in profiles}) != 1 or any(
            p["questions_sha256"] != file_hash(path) for p in profiles):
        raise DataError("Different questions or corpus")
    if len({(p["config"]["context_tokens_single"], p["config"]["context_tokens_compare"])
            for p in profiles}) != 1:
        raise DataError("Different budgets")
    report = {}
    for mode in "AB":
        report[mode] = {}
        baseline = None
        for p in profiles:
            variant = p["config"]["retrieval_query_expansion"]
            if variant in report[mode]:
                raise DataError("Duplicate query expansion")
            rows = measure(questions, p, chunks, mode)
            hits = {r["id"] for r in rows if r["rank"]}
            if baseline is None:
                baseline = hits
            report[mode][variant] = dict(summary=summarize(rows), gains=sorted(hits - baseline),
                                         losses=sorted(baseline - hits), rows=rows)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("questions", type=Path)
    parser.add_argument("profiles", type=Path, nargs="+")
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    chunks = {c["chunk_id"]: c for c in read_jsonl("data/corpus/chunks.jsonl")}
    write_json(args.out, compare(args.questions, [read_json(p) for p in args.profiles], chunks))
