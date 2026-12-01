"""Compare the indexed documentation of one API, retaining chunk-level citations."""
from difflib import SequenceMatcher
import re
from urllib.parse import urlsplit

from .common import VERSIONS
from .evidence import adjacent_passages, chunk_body
from .retrieve import api_sections
from .symbols import SYMBOL


def definition_paragraphs(symbol, chunks):
    """Only align a contiguous run from the start of one matching definition."""
    # Extracted version notes can share the definition URL but have no position.
    chunks = [c for c in chunks if c.get("parent_start") is not None]
    if not chunks:
        return None
    first = chunks[0]
    anchor = urlsplit(first["url"]).fragment
    if not (anchor == symbol or anchor.endswith("." + symbol) or "builtins." + anchor == symbol):
        return None
    if not anchor or first.get("parent_start") != 0 or any(
            not adjacent_passages(left, right) for left, right in zip(chunks, chunks[1:])):
        return None
    bodies = []
    for chunk in chunks:
        body = chunk_body(chunk)
        if chunk.get("parent_end") != chunk["parent_start"] + len(body):
            return None
        bodies.append(body)
    text = "".join(bodies)
    paragraphs = []
    index = 0
    for match in re.finditer(r"[^\n]+(?:\n(?!\n)[^\n]+)*", text):
        while chunks[index]["parent_end"] <= match.start():
            index += 1
        ids = []
        for pos in range(index, len(chunks)):
            if chunks[pos]["parent_start"] >= match.end():
                break
            ids.append(chunks[pos]["chunk_id"])
        paragraphs.append({"text": match.group(), "ids": ids})
    return anchor, paragraphs


def compare_api(name, get_retriever):
    symbol = name.strip().removesuffix("()").strip()
    if not SYMBOL.fullmatch(symbol):
        raise ValueError("Nhập tên API, ví dụ sqlite3.threadsafety hoặc random.sample.")
    index = get_retriever()
    sections = index.api_sections or api_sections(index.chunks)
    sources = {v: [] for v in VERSIONS}
    for i in sorted(sections.get(symbol, ())):
        c = index.chunks[i]
        if c["source_version"] in sources and c["evidence_role"] == "ordinary":
            sources[c["source_version"]].append(c)
    for rows in sources.values():
        rows.sort(key=lambda c: (c["url"], c.get("parent_start") or 0, c["chunk_id"]))
    result = {"symbol": symbol, "sources": sources, "status": "missing", "changes": []}
    if not all(sources.values()):
        return result
    left, right = (definition_paragraphs(symbol, sources[v]) for v in VERSIONS)
    if not left or not right or left[0] != right[0]:
        result["status"] = "unaligned"
        return result
    old, new = left[1], right[1]
    matcher = SequenceMatcher(None, [p["text"] for p in old], [p["text"] for p in new], autojunk=False)
    for tag, i, j, k, m in matcher.get_opcodes():
        if tag != "equal":
            result["changes"].append({VERSIONS[0]: old[i:j], VERSIONS[1]: new[k:m]})
    result["status"] = "changed" if result["changes"] else "identical"
    return result
