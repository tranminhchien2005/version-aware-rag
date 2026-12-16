"""Validate expanded real data offline; sampled retrieval is not answer grading."""
import argparse
from collections import Counter, defaultdict
import random
import time
from pathlib import Path
from urllib.parse import urlsplit

from scripts.audit.paths import archived_path
from src.core.common import source_path
from src.core.common import ROOT, DataError, file_hash, load_config, read_json, read_jsonl, utc_now, write_json
from src.core.evaluation import validate_dataset

APIS = (
    "re.search", "math.isclose", "json.loads", "pathlib.Path.rglob", "datetime.datetime.fromisoformat",
    "collections.Counter", "itertools.groupby", "functools.lru_cache", "typing.TypedDict", "sqlite3.connect",
    "csv.DictReader", "os.path.join", "os.getenv", "subprocess.run", "threading.Thread",
    "concurrent.futures.ThreadPoolExecutor", "statistics.mean", "decimal.Decimal", "fractions.Fraction",
    "bisect.bisect_left", "heapq.heappush", "contextlib.contextmanager", "dataclasses.dataclass", "enum.Enum",
    "argparse.ArgumentParser", "logging.getLogger", "unittest.TestCase", "unittest.mock.patch",
    "urllib.parse.urlsplit", "urllib.request.urlopen", "http.client.HTTPSConnection", "socket.create_connection",
    "ssl.SSLContext", "hashlib.sha256", "hmac.compare_digest", "secrets.token_urlsafe", "random.sample",
    "tempfile.TemporaryDirectory", "shutil.copy2", "weakref.WeakValueDictionary", "copy.deepcopy", "pickle.dumps",
    "struct.pack", "time.perf_counter", "zoneinfo.ZoneInfo", "asyncio.create_task", "builtins.open", "list.append", "str.removeprefix",
)


def inspect(root, baseline):
    from src.retrieval.embedding import SentenceEmbedder
    from src.retrieval.retrieve import Retriever
    from src.core.version_policy import eligible
    config = load_config()
    model = SentenceEmbedder(config)
    index = Retriever.load(root, model, config)
    chunks = index.chunks
    current = {r["chunk_id"]: r for r in chunks}
    original = read_jsonl(baseline / "data/corpus/chunks.jsonl")
    if any(current.get(r["chunk_id"]) != r for r in original):
        raise DataError("Các đoạn gốc không được giữ nguyên")
    manifest = read_json(root / "data/corpus/manifest.json")
    for source in manifest:
        if file_hash(root / source_path(source["local_path"])) != source["sha256"]:
            raise DataError("Hash HTML sai")
    parents = {r["parent_id"]: r for r in read_jsonl(root / "data/corpus/parents.jsonl")}
    parts = defaultdict(list)
    notes = defaultdict(list)
    for row in chunks:
        if "parent_start" in row:
            parts[row["parent_id"]].append(row)
        if row.get("atomic_version_note") is False:
            notes[row["version_note_id"]].append(row)
    for pid, values in parts.items():
        values.sort(key=lambda r: r["parent_start"])
        text = parents[pid]["text"]
        if any(not r["text"].endswith(text[r["parent_start"]:r["parent_end"]]) for r in values):
            raise DataError("Nội dung đoạn không khớp mapping parent")
        if "".join(text[r["parent_start"]:r["parent_end"]] for r in values) != text:
            raise DataError("Mapping parent không giữ toàn bộ văn bản")
    candidates = {r["candidate_id"]: r for r in read_jsonl(root / "data/corpus/history_candidates.jsonl")}
    for cid, values in notes.items():
        values.sort(key=lambda r: r["note_start"])
        candidate = candidates[cid]
        note = candidate["text"][len(candidate["section"]) + 1:]
        # Prefixes may contain both the API subject and short version notes.
        # Offsets describe the exact payload independently of that prefix.
        if any(not r["text"].endswith(note[r["note_start"]:r["note_end"]]) for r in values):
            raise DataError("Nội dung ghi chú không khớp mapping")
        if "".join(note[r["note_start"]:r["note_end"]] for r in values) != note:
            raise DataError("Ghi chú dài bị mất nội dung")
    for row in random.Random(2026).sample(chunks, min(500, len(chunks))):
        if model.token_count(row["text"]) != row["token_count"]:
            raise DataError("Số token đã ghi khác tokenizer")
    for split in ("dev", "test"):
        if file_hash(ROOT / "data/benchmarks" / (split + ".jsonl")) != file_hash(baseline / "data/benchmarks" / (split + ".jsonl")):
            raise DataError("Gold cũ bị thay đổi")
        validate_dataset(read_jsonl(ROOT / "data/benchmarks" / (split + ".jsonl")), chunks_by_id=current)
    proof = root / "frozen_before.json"
    frozen = read_json(proof) if proof.exists() else {"files": {}}
    if any(file_hash(archived_path(p)) != h for p, h in frozen["files"].items()):
        raise DataError("Dữ liệu frozen bị thay đổi")
    rows = []
    known_anchors = {(c["source_version"], urlsplit(c["url"]).fragment) for c in chunks}
    cases = [(api, version) for api in APIS for version in ("3.10", "3.11")]
    cases += [("asyncio.TaskGroup", "3.11"), ("tomllib.load", "3.11"), ("builtins.ExceptionGroup", "3.11"), ("typing.Self", "3.11")]
    for api, version in cases:
        started = time.perf_counter()
        evidence = index.search(f"Python {version}: cách dùng {api}", [version], "B")
        anchors = [urlsplit(r["url"]).fragment for r in evidence]
        expected = api.removeprefix("builtins.")
        hit = expected in anchors
        if any(not eligible(r, version) for r in evidence):
            raise DataError("Truy xuất đưa nguồn sai phiên bản vào B")
        rows.append({"api": api, "version": version, "anchor_found": hit, "anchors": anchors,
                     "exact_anchor_available": (version, expected) in known_anchors,
                     "evidence_ids": [r["chunk_id"] for r in evidence], "elapsed_seconds": time.perf_counter() - started})
    return {"checked_at": utc_now(), "kind": "expanded_corpus_and_sampled_retrieval_not_answer_quality",
            "root": str(root), "pages": len(manifest), "pages_by_version": dict(Counter(s["source_version"] for s in manifest)),
            "pages_by_category": dict(Counter(urlsplit(s["url"]).path.split('/')[2] for s in manifest)),
            "chunks": len(chunks), "chunks_by_version": dict(Counter(c["source_version"] for c in chunks)),
            "parents": len(parents), "embedding": model.identity, "index_shape": list(index.vectors.shape),
            "corpus_version": index.corpus_version, "largest_chunk_tokens": max(r["token_count"] for r in chunks),
            "unreviewed_history_candidates": len(candidates), "split_long_notes": len(notes),
            "published_history_notes": sum(r["evidence_role"] == "history_note" for r in chunks),
            "preserved_baseline_chunks": len(original), "old_gold_unchanged_and_valid": True,
            "frozen_files_unchanged": len(frozen["files"]) if proof.exists() else None, "sampled_api_queries": len(rows),
            "sampled_api_anchor_hits": sum(r["anchor_found"] for r in rows), "retrieval": rows,
            "sampled_queries_with_exact_anchor": sum(r["exact_anchor_available"] for r in rows),
            "live_gemini_called": False,
            "notice": "Checks source identity, token bounds, lossless splitting, index integrity and sampled API retrieval. No new answer-quality score or human-approved history claims are inferred."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT / "data/corpus/corpora/full_20261126")
    parser.add_argument("--baseline", type=Path, default=ROOT / "data/corpus/corpora/baseline_20261126")
    parser.add_argument("--out", type=Path, default=ROOT / "results/audits/corpus_expansion_20261126.json")
    args = parser.parse_args()
    result = inspect(args.root, args.baseline)
    write_json(args.out, result)
    print({key: value for key, value in result.items() if key != "retrieval"}, flush=True)


if __name__ == "__main__":
    main()
