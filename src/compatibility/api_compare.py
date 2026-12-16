"""Compare the indexed documentation of one API, retaining chunk-level citations."""
from difflib import SequenceMatcher
import re
from urllib.parse import urlsplit

from ..core.common import VERSIONS
from ..retrieval.document_index import api_sections
from ..verification.evidence import adjacent_passages, chunk_body
from ..retrieval.symbols import SYMBOL


_API_KIND = r"(?:function|method|decorator|class|module|macro|property|attribute|constant|exception)"
_KIND_END = r"(?=$|[.,;:]|\s+(?:deprecated|used|enabling|because|as|in|from)\b)"
_MODIFIERS = r"(?:(?:deprecated|undocumented|private) )*"
_API_TOKEN = SYMBOL.pattern + r"(?:\s*\(\s*\))?"
_API_LIST = rf"{_API_TOKEN}(?:(?:\s*,\s*(?:and )?|\s+and\s+){_API_TOKEN})*"


def matching_anchor(symbol, chunk):
    anchor = urlsplit(chunk["url"]).fragment
    if anchor and (anchor == symbol or anchor.endswith("." + symbol) or "builtins." + anchor == symbol):
        return anchor
    return None


def section_paragraphs(chunks, *, prose_only=False):
    """Reassemble a validated section and retain all IDs covering each paragraph."""
    if not chunks or chunks[0].get("parent_start") != 0 or any(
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
    fences = iter(re.finditer(r"(?m)^```(?:python)?[ \t]*$", text)) if prose_only else iter(())
    fence = next(fences, None)
    in_code = False
    for match in re.finditer(r"[^\n]+(?:\n(?!\n)[^\n]+)*", text):
        while fence is not None and fence.start() <= match.start():
            in_code = not in_code
            fence = next(fences, None)
        if in_code:
            continue
        while chunks[index]["parent_end"] <= match.start():
            index += 1
        ids = []
        for pos in range(index, len(chunks)):
            if chunks[pos]["parent_start"] >= match.end():
                break
            ids.append(chunks[pos]["chunk_id"])
        paragraphs.append({"text": match.group(), "ids": ids})
    return paragraphs


def definition_paragraphs(symbol, chunks):
    """Only align a contiguous run from the start of one matching definition."""
    # Extracted version notes can share the definition URL but have no position.
    chunks = [c for c in chunks if c.get("parent_start") is not None]
    if not chunks or not (anchor := matching_anchor(symbol, chunks[0])):
        return None
    paragraphs = section_paragraphs(chunks)
    if paragraphs is None:
        return None
    return anchor, paragraphs


def _api_name(name):
    return re.escape(name) + r"(?!\w|\.\w)(?:\s*\(\s*\))?"


def addition_evidence(symbol, chunks, version):
    definitions = [c for c in chunks if c.get("parent_start") == 0 and matching_anchor(symbol, c)]
    if len(definitions) != 1:
        return []
    definition, = definitions
    parts = matching_anchor(symbol, definition).split(".")
    names = "|".join(_api_name(".".join(parts[i:])) for i in range(len(parts)))
    marker = re.compile(r"(?:New in|Added in) version " + re.escape(version) + r"(?:\.?|:\s*(.+))")

    def introduces_api(text):
        match = marker.fullmatch(" ".join(text.split()))
        if not match:
            return False
        detail = match[1]
        if detail is None:
            return True
        return bool(re.match(rf"[Aa]dded (?:the )?(?:{names})(?:\s+{_API_KIND})?\s*(?:\.|$)", detail)
                    or re.search(rf"(?:^|\.\s+)(?:{names}) was added\b", detail))

    section = [c for c in chunks if definition.get("parent_id") and all(
        c.get(field) == definition.get(field) for field in ("url", "source_id", "parent_id", "source_sha256")
    )]
    for chunk in section:
        if chunk.get("atomic_version_note") and introduces_api(body := chunk_body(chunk).strip()):
            return [{"text": body, "ids": [chunk["chunk_id"]]}]
    positioned = [c for c in section if c.get("parent_start") is not None]
    return [p for p in section_paragraphs(positioned, prose_only=True) or () if introduces_api(p["text"])]


def removal_mentions(symbol, paragraph):
    """Match explicit subjects in supported removal-note formats."""
    text = " ".join(paragraph.split())
    name = _api_name(symbol)
    if re.match(rf"Removed (?:the )?{_MODIFIERS}@?{name}"
                rf"(?:\s+{_API_KIND}{_KIND_END}|\s+used for\b|\s*[.,]|$)", text):
        return True
    if names := re.match(rf"({_API_LIST}) (?:has|have) been removed\b", text):
        return symbol in SYMBOL.findall(names[1])

    module, dot, relative_name = symbol.partition(".")
    if not dot:
        return False
    if group := re.match(rf"Removed from the {re.escape(module)} module:\s*(.*)", text):
        # A subject begins a clause in the list. Replacement names such as
        # "use inspect.signature()" cannot establish a removal.
        subjects = rf"(?:^|\.\s+)(?:The )?{_MODIFIERS}({_API_LIST})\s+{_API_KIND}s?{_KIND_END}"
        return any(relative_name in SYMBOL.findall(match[1]) for match in re.finditer(subjects, group[1]))
    if names := re.match(rf"Removed (?:the )?{_MODIFIERS}{re.escape(module)} "
                         rf"(?:functions|methods|classes) ({_API_LIST})\s*\.", text):
        return relative_name in SYMBOL.findall(names[1])
    owner, _, member = symbol.rpartition(".")
    return bool(re.match(rf"Removed (?:the )?{_MODIFIERS}{_api_name(member)}\s+{_API_KIND}"
                         rf"\s+(?:from {re.escape(owner)}|in the {re.escape(owner)} module)(?!\w|\.\w)", text))


def removal_evidence(symbol, chunks, older_sources, version):
    anchors = {anchor for c in older_sources if c.get("parent_start") == 0
               and (anchor := matching_anchor(symbol, c))}
    if len(anchors) > 1:
        return [], []
    canonical = next(iter(anchors), symbol)
    page = f"https://docs.python.org/{version}/whatsnew/{version}.html#"
    c_api = "whatsnew" + version.replace(".", "") + "-c-api-removed"
    sections = {page + anchor: [] for anchor in ("removed", c_api)}
    for chunk in chunks:
        url = chunk["url"]
        if (url in sections and chunk["source_version"] == version and chunk["evidence_role"] == "ordinary"
                and chunk.get("parent_start") is not None):
            sections[url].append(chunk)
    evidence = []
    for section in sections.values():
        section.sort(key=lambda chunk: chunk["parent_start"])
        evidence.extend(p for p in section_paragraphs(section, prose_only=True) or ()
                        if removal_mentions(canonical, p["text"]))
    return evidence, [chunk for section in sections.values() for chunk in section]


def compare_api(name, get_index):
    symbol = name.strip().removesuffix("()").strip()
    if not SYMBOL.fullmatch(symbol):
        raise ValueError("Nhập tên API, ví dụ sqlite3.threadsafety hoặc random.sample.")
    index = get_index()
    sections = index.api_sections or api_sections(index.chunks)
    sources = {v: [] for v in VERSIONS}
    for i in sorted(sections.get(symbol, ())):
        c = index.chunks[i]
        if c["source_version"] in sources and c["evidence_role"] == "ordinary":
            sources[c["source_version"]].append(c)
    for rows in sources.values():
        rows.sort(key=lambda c: (c["url"], c.get("parent_start") or 0, c["chunk_id"]))
    result = {"symbol": symbol, "sources": sources, "status": "missing", "changes": []}
    older, newer = VERSIONS
    if not sources[older] or not sources[newer]:
        if sources[newer]:
            evidence = addition_evidence(symbol, sources[newer], newer)
            status, cited = "added", sources[newer]
        else:
            evidence, cited = removal_evidence(symbol, index.chunks, sources[older], newer)
            status = "removed"
        if evidence:
            ids = {cid for paragraph in evidence for cid in paragraph["ids"]}
            result.update(status=status, lifecycle={"version": newer, "evidence": evidence,
                          "urls": {c["chunk_id"]: c["url"] for c in cited if c["chunk_id"] in ids}})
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
