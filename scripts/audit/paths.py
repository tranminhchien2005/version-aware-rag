"""Locate inputs named in immutable manifests from the original repository."""
from src.core.common import ROOT


def relocated(name):
    if name.startswith("results/"):
        tail = name.removeprefix("results/")
        if tail.startswith(("experiments/", "audits/")):
            return name
        experiment = tail.startswith(("runs/", "frozen/", "test24", "expanded28", "dev_", "live_smoke",
                                      "version_differences", "deprecation_runs", "history_answer_fix_runs"))
        return ("results/experiments/" if experiment else "results/audits/") + tail
    if name.startswith("data/"):
        tail = name.removeprefix("data/")
        if tail.startswith(("corpus/", "sources/", "benchmarks/")):
            return name
        if tail.startswith(("raw/", "sources.", "sources_")):
            return "data/sources/" + tail
        if tail.startswith(("corpora/", "p13_", "qa312/", "index/", "history_candidates.",
                            "history_reviews.", "manifest.", "chunks.", "chunk_meta.", "parents.")):
            folder, sep, nested = tail.partition("/data/")
            return "data/corpus/" + folder + ("/" + relocated("data/" + nested) if sep else "")
        return "data/benchmarks/" + tail
    return name


def archived_path(name):
    """Map paths only. The recorded SHA-256 still has to match the actual file."""
    return ROOT / relocated(name)
