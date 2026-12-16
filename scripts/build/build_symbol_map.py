"""Build source-backed symbol aliases without changing chunks or embeddings."""
import argparse
from collections import Counter
from pathlib import Path

from src.core.common import ROOT
from src.retrieval.symbols import build_symbol_map


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    data = build_symbol_map(args.root)
    print({"map_version": data["map_version"], "entries": len(data["entries"]),
           "by_kind": dict(Counter(e["kind"] for e in data["entries"]))}, flush=True)


if __name__ == "__main__":
    main()
