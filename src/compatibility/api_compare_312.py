"""Offline Python 3.11–3.12 comparisons for documented compatibility changes."""
from dataclasses import dataclass
from pathlib import Path

from ..core.common import ROOT, DataError
from .compatibility_explain import (RULE_SOURCES, SNAPSHOT_PATH as NEW_SNAPSHOT,
                                    load_compatibility_sources, load_document_snapshot)
from .compatibility_rules import API_RULES


BASELINE_VERSION = "3.11"
BASELINE_SNAPSHOT = Path("data/corpus/index/api_compare_311.json")
OLD = "https://docs.python.org/3.11/"


@dataclass(frozen=True)
class _Baseline:
    rule_id: str
    url: str
    markers: tuple[str, ...]
    summary: str | None = None


_BASELINES = (
    _Baseline("PY-PATH-GLOB-CASE", OLD + "library/pathlib.html#pathlib.Path.glob",
              ("path.glob(pattern)", "glob the given relative pattern"),
              "Python 3.12 thêm tham số case_sensitive cho Path.glob()."),
    _Baseline("PY-PATH-RGLOB-CASE", OLD + "library/pathlib.html#pathlib.Path.rglob",
              ("path.rglob(pattern)", "this is like calling path.glob"),
              "Python 3.12 thêm tham số case_sensitive cho Path.rglob()."),
    _Baseline("PY-RANDOM-RANDRANGE-FLOAT", OLD + "library/random.html#random.randrange",
              ("currently randrange(10.0) is losslessly converted", "exception raised for non-integer values"),
              "Python 3.11 còn chuyển 10.0 thành 10 dù phép chuyển đã bị đánh dấu deprecated. "
              "Python 3.12 báo TypeError với đầu vào này."),
    _Baseline("PY-CONFIGPARSER-SAFE", OLD + "whatsnew/3.11.html#standard-library",
              ("will be removed in python 3.12: the configparser.safeconfigparser class",)),
    _Baseline("PY-ASYNCHAT-REMOVED", OLD + "library/asynchat.html#module-asynchat",
              ("asynchat module is deprecated", "will be removed in version 3.12")),
    _Baseline("PY-ASYNCORE-REMOVED", OLD + "library/asyncore.html#module-asyncore",
              ("asyncore module is deprecated", "will be removed in version 3.12")),
    _Baseline("PY-IMP-REMOVED", OLD + "library/imp.html#module-imp",
              ("imp module is deprecated in favor of importlib", "will be removed in version 3.12")),
    _Baseline("PY-IMPORTLIB-FINDER", OLD + "library/importlib.html#importlib.abc.Finder",
              ("class importlib.abc.finder", "use metapathfinder or pathentryfinder instead")),
    _Baseline("PY-PKGUTIL-IMPIMPORTER", OLD + "library/pkgutil.html#pkgutil.ImpImporter",
              ("class pkgutil.impimporter", "pep 302 finder that wraps")),
    _Baseline("PY-PKGUTIL-IMPLOADER", OLD + "library/pkgutil.html#pkgutil.ImpLoader",
              ("class pkgutil.imploader", "loader that wraps")),
)

BASELINE_MARKERS = {item.url: item.markers for item in _BASELINES}
_RULES = {rule.rule_id: rule for rule in API_RULES}
_TOPICS = {_RULES[item.rule_id].symbol: item for item in _BASELINES}
COMPARISON_APIS = tuple(_TOPICS)


def compare_api_312(name, *, old_path=ROOT / BASELINE_SNAPSHOT, new_path=ROOT / NEW_SNAPSHOT):
    symbol = name.strip().removesuffix("()").strip()
    if symbol not in _TOPICS:
        raise DataError("API này chưa nằm trong danh mục đối chiếu 3.11 và 3.12.")
    baseline = _TOPICS[symbol]
    old = load_document_snapshot(old_path, BASELINE_VERSION, BASELINE_MARKERS)
    new = load_compatibility_sources(new_path)
    rule = _RULES[baseline.rule_id]
    primary, *references = (new["passages"][url] for url in RULE_SOURCES[baseline.rule_id])
    return {
        "symbol": symbol,
        "summary": baseline.summary or rule.message("3.12"),
        "sources": {"3.11": old["passages"][baseline.url], "3.12": primary},
        "references": references,
        "suggestion": rule.suggestion,
        "snapshots": {"3.11": old["snapshot_id"], "3.12": new["snapshot_id"]},
    }
