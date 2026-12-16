"""Refresh the bundled offline Python 3.12 library excerpts."""
from concurrent.futures import ThreadPoolExecutor

from scripts.build.build_compatibility_sources import _get_page
from src.retrieval.chunk import extract_units
from src.core.common import digest, write_json
from src.retrieval.qa312 import BASE, INDEX, MODULES


def fetch(module):
    url = f"{BASE}{module}.html"
    content, title = _get_page(url, version="3.12")
    sections = {}
    for unit in extract_units(content, {"module": module}):
        if unit["anchor"].startswith(module + "."):
            # Keep the opening definition and qualifiers in documentation order.
            text = "\n\n".join(unit["blocks"])
            sections[unit["anchor"]] = text[:5000]
    if not sections:
        raise ValueError(f"Không tìm được mục API ở {url}")
    return {"title": title, "sha256": digest(content), "sections": sections}


def main():
    with ThreadPoolExecutor(max_workers=4) as pool:
        pages = dict(zip(MODULES, pool.map(fetch, MODULES), strict=True))
    write_json(INDEX, {"version": "3.12", "license_url": "https://docs.python.org/3.12/license.html",
                       "pages": pages, "checksum": digest(pages)})
    print(sum(len(page["sections"]) for page in pages.values()), "API")


if __name__ == "__main__":
    main()
