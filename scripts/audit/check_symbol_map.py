"""Offline source-selection checks; separate new C cases from old regressions."""
import argparse
from collections import Counter
from pathlib import Path

from scripts.audit.check_expanded_corpus import APIS
from src.core.common import ROOT, file_hash, load_config, read_json, read_jsonl, utc_now, write_json
from src.retrieval.symbols import MAP_PATH


# Fixed source subjects, authored without inspecting their retrieval results.
C_CASES = (
    "PyList_Append", "PyList_GetItem", "PyList_SetItem", "PyList_New",
    "PyDict_SetItem", "PyDict_GetItem", "PyDict_New", "PyTuple_New",
    "PyTuple_GetItem", "PyUnicode_FromString", "PyUnicode_AsUTF8", "PyBytes_FromString",
    "PyLong_FromLong", "PyLong_AsLong", "PyFloat_FromDouble", "PyFloat_AsDouble",
    "PyObject_GetAttrString", "PyObject_SetAttrString", "PyObject_IsTrue", "PyObject_Str",
    "PyErr_SetString", "PyErr_Occurred", "PyErr_Clear", "PyImport_ImportModule",
)


def covered(span, evidence):
    cursor = span["start"]
    chunks = sorted((c for c in evidence if c.get("parent_id") == span["parent_id"]
                     and c.get("parent_start") is not None), key=lambda c: c["parent_start"])
    for c in chunks:
        if c["parent_end"] <= cursor:
            continue
        if c["parent_start"] > cursor:
            break
        cursor = c["parent_end"]
        if cursor >= span["end"]:
            return True
    return False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        raise ValueError("Choose a new result path")
    protected = [ROOT / "data/corpus" / p for p in ("chunks.jsonl", "parents.jsonl", "manifest.json", "chunk_meta.json",
        "history_reviews.json", "index/meta.json", "index/vectors.npy")]
    protected += [ROOT / "data/benchmarks" / name for name in ("dev.jsonl", "test.jsonl")]
    protected += list((ROOT / "results/experiments/frozen").rglob("*"))
    protected = [p for p in protected if p.is_file()]
    before_hashes = {p.relative_to(ROOT).as_posix(): file_hash(p) for p in protected}
    from src.retrieval.embedding import SentenceEmbedder
    from src.retrieval.retrieve import Retriever
    from src.core.version_policy import eligible
    config = load_config()
    searcher = Retriever.load(ROOT, SentenceEmbedder(config), config)
    baseline = Retriever(searcher.chunks, searcher.vectors, searcher.embedder, searcher.meta, config)
    mapping = read_json(ROOT / MAP_PATH)
    rows = []
    cases = [(api, v, "c_api_new") for api in C_CASES for v in ("3.10", "3.11")]
    cases += [(api, v, "previous_102") for api in APIS for v in ("3.10", "3.11")]
    cases += [(api, "3.11", "previous_102") for api in ("asyncio.TaskGroup", "tomllib.load", "builtins.ExceptionGroup", "typing.Self")]
    for api, version, group in cases:
        q = f"Python {version}: cách dùng {api}"
        symbol = "c." + api if group == "c_api_new" else api
        entries = [e for e in mapping["entries"] if e["symbol"] == symbol and e["source_version"] == version]
        results = {}
        for label, r in (("before", baseline), ("after", searcher)):
            evidence = r.search(q, [version], "B")
            assert all(eligible(c, version) for c in evidence)
            section = searcher.api_sections.get(symbol, set())
            section_ids = {searcher.chunks[i]["chunk_id"] for i in section if searcher.chunks[i]["source_version"] == version}
            results[label] = {"ids": [c["chunk_id"] for c in evidence],
                "subject_source_hit": bool(section_ids.intersection(c["chunk_id"] for c in evidence)),
                # For C definitions, require the signature AND the first prose
                # block. For table methods, require row AND class applicability.
                "required_spans_covered": all(covered(s, evidence) for s in entries[0]["spans"][:2]) if entries else None}
        rows.append({"api": api, "version": version, "group": group, "map_entries": len(entries), **results})
        if group == "c_api_new" or api in ("list.append", "hashlib.sha256"):
            print(group, api, version, results["before"]["subject_source_hit"], results["after"]["subject_source_hit"],
                  results["after"]["required_spans_covered"], flush=True)
    expanded = []
    for split in ("dev", "test"):
        for q in read_jsonl(ROOT / ("data/benchmarks/expanded_20261126/" + split + ".jsonl")):
            if q["expected_action"] != "answer":
                continue
            counts = {}
            for label, r in (("before", baseline), ("after", searcher)):
                ids = {c["chunk_id"] for c in r.search(q["question"], q["requested_versions"], "B")}
                counts[label] = any(set(group) <= ids for group in q["acceptable_evidence_sets"])
            expanded.append({"question_id": q["question_id"], **counts})
    assert all(file_hash(ROOT / p) == h for p, h in before_hashes.items())
    summary = {}
    for group in ("c_api_new", "previous_102"):
        selected = [r for r in rows if r["group"] == group]
        summary[group] = {"queries": len(selected),
            "before_subject_hits": sum(r["before"]["subject_source_hit"] for r in selected),
            "after_subject_hits": sum(r["after"]["subject_source_hit"] for r in selected),
            "mapped_cases": sum(bool(r["map_entries"]) for r in selected),
            "before_complete_spans": sum(r["before"]["required_spans_covered"] is True for r in selected),
            "after_complete_spans": sum(r["after"]["required_spans_covered"] is True for r in selected)}
    report = {"created_at": utc_now(), "kind": "offline_symbol_retrieval_not_answer_grading",
        "human_reviewed": False, "live_gemini_called": False,
        "base_corpus_version": baseline.corpus_version, "corpus_version": searcher.corpus_version,
        "map_version": mapping["map_version"], "map_sha256": file_hash(ROOT / MAP_PATH),
        "map_entries": len(mapping["entries"]), "by_kind": dict(Counter(e["kind"] for e in mapping["entries"])),
        "summary": summary, "rows": rows, "expanded_regressions": expanded,
        "unchanged_files": before_hashes,
        "source_hashes": {p: file_hash(ROOT / p) for p in
            ("src/retrieval/chunk.py", "src/retrieval/symbols.py", "src/retrieval/retrieve.py", "scripts/build/build_symbol_map.py", "scripts/audit/check_symbol_map.py", "scripts/evaluate/cli.py", "app.py")}}
    write_json(args.out, report)
    print(summary, flush=True)
    print({"expanded_complete_before": sum(r["before"] for r in expanded),
           "expanded_complete_after": sum(r["after"] for r in expanded), "questions": len(expanded)}, flush=True)


if __name__ == "__main__":
    main()
