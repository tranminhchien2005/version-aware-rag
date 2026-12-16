"""Compare full evidence sets before and after context selection on P1 dev profiles."""
import argparse
from collections import Counter
from pathlib import Path

from src.core.common import DataError, file_hash, read_json, read_jsonl, write_json
from src.retrieval.query_terms import VI_ACCENTS, VI_ACCENTS_HYBRID


SETS = ("dev", "p1_vi_multi_dev", "p1_vi_dev", "vietnamese_hybrid_dev_20261202")


def complete_rank(ids, groups):
    positions = {cid: i for i, cid in enumerate(ids, 1)}
    return min((max(positions[k] for k in group) for group in groups
                if group and all(k in positions for k in group)), default=None)


def trace(q, profile, urls):
    before, after = profile["pre_context_ids"], profile["ranked_ids"]
    skips = {s["id"]: s for s in profile["context_skips"]}
    if (len(set(before)) != len(before) or not skips.keys() <= set(before)
            or [k for k in before if k not in skips] != after
            or profile["tokens"] > profile["context_limit"]):
        raise DataError(f"Invalid selection log for {q['question_id']}")
    groups = q["acceptable_evidence_sets"]
    pre, post = (complete_rank(ids, groups) for ids in (before, after))
    if post != profile["first_complete_rank"]:
        raise DataError(f"Rank mismatch for {q['question_id']}")
    targets = {urls[k] for group in groups for k in group}
    status = "complete" if post else "lost_in_context" if pre else (
        "partial_or_same_url" if any(urls[k] in targets for k in before) else "no_target_url")
    relevant = {k for group in groups for k in group}
    pool_ranks = [next((i for i, k in enumerate(pool["pool"], 1) if urls[k] in targets), None)
                  for pool in profile.get("api_candidates", [])]
    return dict(before=pre, after=post, status=status, pool_url_ranks=pool_ranks,
                skipped_gold=[s for k, s in skips.items() if k in relevant])


def summarize(folder):
    urls = {c["chunk_id"]: c["url"] for c in read_jsonl("data/corpus/chunks.jsonl")}
    rows = []
    for name in SETS:
        reports = [read_json(folder / f"{name}_{v}.json") for v in (VI_ACCENTS, VI_ACCENTS_HYBRID)]
        path = reports[0]["questions_file"]
        if (len({r["corpus_version"] for r in reports}) != 1
                or {r["questions_sha256"] for r in reports} != {file_hash(path)}):
            raise DataError(f"Input mismatch for {name}")
        for q, direct, hybrid in zip(read_jsonl(path), *(r["rows"] for r in reports), strict=True):
            if q["split"] != "dev" or not q["question_id"] == direct["question_id"] == hybrid["question_id"]:
                raise DataError(f"Question mismatch for {name}")
            if q["expected_action"] != "answer":
                continue
            for mode in "AB":
                rows.append(dict(dataset=name, question_id=q["question_id"], mode=mode,
                                 direct=trace(q, direct["modes"][mode], urls),
                                 hybrid=trace(q, hybrid["modes"][mode], urls)))
    totals = {m: {v: dict(Counter(r[v]["status"] for r in rows if r["mode"] == m))
                  for v in ("direct", "hybrid")} for m in "AB"}
    return dict(totals=totals, rows=rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    result = summarize(args.folder)
    write_json(args.output, result)
    print(result["totals"])
