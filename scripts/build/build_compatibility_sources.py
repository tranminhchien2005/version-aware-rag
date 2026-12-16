"""Build version-pinned documentation for compatibility explanations and comparisons."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from pathlib import Path
from urllib.parse import urldefrag

import requests

from src.retrieval.chunk import extract_units
from src.compatibility.api_compare_312 import BASELINE_MARKERS, BASELINE_SNAPSHOT, BASELINE_VERSION
from src.retrieval.collect import validate_response
from src.core.common import ROOT, DataError, digest, utc_now, write_json
from src.compatibility.compatibility_explain import (SNAPSHOT_PATH, SOURCE_MARKERS, VERSION, document_module,
                                       load_document_snapshot, passage_id)


_SNAPSHOTS = {BASELINE_VERSION: (BASELINE_SNAPSHOT, BASELINE_MARKERS), VERSION: (SNAPSHOT_PATH, SOURCE_MARKERS)}


def _get_page(url, *, version):
    response = requests.get(url, timeout=(10, 25), headers={"User-Agent": "VersionRAG/1.0 (Python documentation)"})
    title = validate_response(response, version)
    return response.content, title


def _select_blocks(unit, markers, url):
    normalized = [" ".join(block.casefold().split()) for block in unit["blocks"]]
    indices = set()
    for marker in markers:
        selected = next((index for index, block in enumerate(normalized) if marker in block), None)
        if selected is None:
            raise DataError(f"Không xác nhận được nội dung cần dẫn ở {url}. Thiếu cụm {marker!r}.")
        indices.add(selected)
    return "\n\n".join(unit["blocks"][index] for index in sorted(indices))


def build_snapshot(path, *, version=VERSION, get_page=None):
    _, source_markers = _SNAPSHOTS[version]
    get_page = get_page or partial(_get_page, version=version)
    page_urls = list(dict.fromkeys(urldefrag(url)[0] for url in source_markers))
    with ThreadPoolExecutor(max_workers=4) as pool:
        pages = dict(zip(page_urls, pool.map(get_page, page_urls), strict=True))
    page_meta = {}
    passages = {}
    for url, (content, title) in pages.items():
        page_hash = digest(content)
        module = document_module(url)
        page_meta[url] = {"title": title, "sha256": page_hash}
        units = {unit["anchor"]: unit for unit in extract_units(content, {"module": module})}
        for source_url, markers in source_markers.items():
            page, fragment = urldefrag(source_url)
            if page != url:
                continue
            if fragment not in units:
                raise DataError(f"Không tìm thấy mục tài liệu {source_url}.")
            unit = units[fragment]
            text = _select_blocks(unit, markers, source_url)
            passages[source_url] = {"chunk_id": passage_id(page_hash, source_url, text),
                                    "source_id": "compat_" + digest(url)[:16], "source_version": version,
                                    "module": module, "section": unit["section"], "url": source_url, "text": text,
                                    "evidence_role": "ordinary", "history_targets": [], "source_sha256": page_hash}
    snapshot = {"schema_version": 1, "source_version": version, "retrieved_at": utc_now(),
                "license_url": f"https://docs.python.org/{version}/license.html", "pages": page_meta, "passages": passages}
    snapshot["snapshot_id"] = digest(snapshot)
    write_json(path, snapshot)
    return load_document_snapshot(path, version, source_markers)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", choices=tuple(_SNAPSHOTS), default=VERSION)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--refresh", action="store_true", help="Tải lại các mục nguồn và thay snapshot đã lưu.")
    args = parser.parse_args(argv)
    path, source_markers = _SNAPSHOTS[args.version]
    output = args.out or ROOT / path
    snapshot = (load_document_snapshot(output, args.version, source_markers) if output.exists() and not args.refresh
                else build_snapshot(output, version=args.version))
    print(f"Python {args.version} · {len(snapshot['pages'])} trang · {len(snapshot['passages'])} mục · "
          f"{snapshot['snapshot_id']}")


if __name__ == "__main__":
    main()
