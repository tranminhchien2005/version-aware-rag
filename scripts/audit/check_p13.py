"""Real retrieval with a deterministic fixture client. No Gemini calls."""
from itertools import combinations

from src.core.common import (PILOT_ROOT, PILOT_VERSIONS, ROOT, STDLIB_ROOT, empty_usage, file_hash,
                        load_config, read_json, write_json)
from src.generation.llm_client import LLMReply
from src.core.pipeline import Pipeline
from src.core.runtime import make_retriever


def cases():
    for name in ("itertools.batched", "math.sumprod", "pathlib.Path.walk", "statistics.mean",
                 "json.loads", "tomllib.loads"):
        yield f"Python 3.12 mô tả {name} thế nào?", ["3.12"], name, "answer"
    for pair in combinations(PILOT_VERSIONS, 2):
        for name in ("pathlib.Path.glob", "statistics.median", "math.sqrt", "json.dumps"):
            yield f"So sánh chữ ký {name} trong Python {' và '.join(pair)}.", list(pair), name, "answer"
    yield "Python 3.11 có math.sqrt không?", ["3.12"], "", "clarify"
    yield "So sánh Python 3.10, 3.11 và 3.12.", [], "", "clarify"
    yield "Python 3.13 có math.sqrt không?", [], "", "out_of_scope"
    yield "Cách gọi math.sqrt?", [], "", "clarify"
    yield "So sánh tomllib.loads", ["3.10", "3.12"], "", "insufficient_evidence"
    yield "So sánh itertools.batched", ["3.11", "3.12"], "", "insufficient_evidence"


def extended_cases():
    yield from cases()
    for name in ("random.binomialvariate", "os.path.splitroot", "logging.getHandlerNames",
                 "sys.monitoring.get_tool", "asyncio.TaskGroup", "csv.reader"):
        yield f"Python 3.12 mô tả {name} thế nào?", ["3.12"], name, "answer"
    for name, version in (("sqlite3.connect", "3.10"), ("tempfile.NamedTemporaryFile", "3.11"),
                          ("subprocess.run", "3.10"), ("re.search", "3.11")):
        yield f"So sánh {name} trong Python {version} và 3.12.", [version, "3.12"], name, "answer"
    yield "So sánh random.binomialvariate", ["3.10", "3.12"], "", "insufficient_evidence"
    yield "So sánh os.path.splitroot", ["3.11", "3.12"], "", "insufficient_evidence"


class FixtureClient:
    def __init__(self, name):
        self.name = name

    def complete(self, system, payload, schema, purpose):
        if purpose == "generate":
            claims = []
            for version in payload["requested_versions"]:
                match = next((c for c in payload["evidence"] if c["source_version"] == version
                              and c["url"].endswith("#" + self.name)), None)
                if match:
                    claims.append(dict(text=f"Tài liệu có mục {self.name}.", applies_to=[version],
                                       evidence_ids=[match["chunk_id"]]))
            data = dict(status="answer" if claims else "insufficient_evidence", claims=claims)
        else:
            assert purpose == "verify"
            data = dict(question_coverage=dict(complete=True, reason="Giả lập."),
                        verdicts=[dict(claim_id=c["claim_id"], label="supported", reason="Giả lập.",
                                       evidence_ids=c["evidence_ids"]) for c in payload["claims"]])
        return LLMReply(data, empty_usage(), "offline_fixture")


def check(*, stdlib=False):
    import torch
    torch.set_num_threads(4)
    root = STDLIB_ROOT if stdlib else PILOT_ROOT
    config = load_config(root)
    rt = make_retriever(config, root)
    result = []
    for question, versions, name, expected in (extended_cases() if stdlib else cases()):
        pipe = Pipeline(rt, FixtureClient(name), config)
        a, b, c = pipe.run_paired(question, versions)
        assert b["evidence"] == c["evidence"] and b["draft_claims"] == c["draft_claims"]
        assert all(p["source_version"] in versions for p in b["evidence"])
        assert all(r["status"] != "error" for r in (a, b, c)), [r["error"] for r in (a, b, c)]
        if expected != "answer":
            assert not any(r["llm_calls"] for r in (a, b, c))
        target = {v: [p["chunk_id"] for p in b["evidence"] if p["source_version"] == v
                      and p["url"].endswith("#" + name)] for v in versions} if name else {}
        ok = (all(r["status"] == expected for r in (b, c)) and all(target.values())
              and (expected == "answer" or a["status"] == expected))
        if name == "pathlib.Path.glob":
            ok &= all(any("Path.glob(pattern" in p["text"] and ("case_sensitive" in p["text"]) == (v == "3.12")
                          for p in b["evidence"] if p["chunk_id"] in ids) for v, ids in target.items())
        result.append(dict(question=question, versions=versions, expected=expected, passed=ok,
                           statuses={r["mode"]: r["status"] for r in (a,b,c)}, target=target,
                           ids={r["mode"]: r["retrieved_ids"] for r in (a,b,c)}))
        print(ok, question, flush=True)
    assert rt.corpus_version == read_json(root / "snapshot.json")["corpus_version"]
    report = dict(synthetic_generation=True, corpus=rt.corpus_version, rows=result,
                  default_config_sha256=file_hash(ROOT / "config.json"))
    write_json(root / "checks.json", report)
    if len(result) != (36 if stdlib else 24) or not all(r["passed"] for r in result):
        raise RuntimeError("Pilot checks failed")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--stdlib", action="store_true")
    check(stdlib=parser.parse_args().stdlib)
