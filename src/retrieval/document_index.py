"""Validated documentation and API anchors, independent of search vectors."""
from dataclasses import dataclass
from pathlib import Path
import re
from urllib.parse import urlsplit

from ..core.common import DataError, digest, file_hash, read_json, read_jsonl
from .symbols import MAP_INPUTS, MAP_PATH, SYMBOL, load_symbol_map
from ..core.version_policy import validate_chunk


CHUNKS_PATH = "data/corpus/chunks.jsonl"
META_PATH = "data/corpus/index/meta.json"
# Python documentation uses case-sensitive qualified names as anchor IDs.
QUALIFIED_NAME = re.compile(r"\b[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)+\b")
_VERSION_CLAUSE = r"(?i:Python\s+3\.\d+(?:\.\d+)?(?:\s+(?:và|and)\s+(?:Python\s+)?3\.\d+(?:\.\d+)?)?)"
_EXACT_API_QUERY = re.compile(
    rf"(?:{_VERSION_CLAUSE}\s*:\s*)?(?P<quote>`?)(?P<symbol>{SYMBOL.pattern})(?:\s*\(\s*\))?(?P=quote)"
    rf"(?:\s+(?i:trong|in)\s+{_VERSION_CLAUSE})?"
)


@dataclass(frozen=True)
class DocumentIndex:
    chunks: list[dict]
    meta: dict
    api_sections: dict[str, set[int]]
    symbol_focus: dict[str, set[int]]
    symbol_map_version: str | None


def document_index_files(root):
    root = Path(root)
    base = (root / CHUNKS_PATH, root / META_PATH)
    symbol_map = root / MAP_PATH
    if symbol_map.is_file():
        return (*base, symbol_map, *(root / filename for filename, _ in MAP_INPUTS))
    return base


def api_sections(chunks, symbol_sections=None):
    sections = {}
    for index, chunk in enumerate(chunks):
        anchor = urlsplit(chunk["url"]).fragment
        builtin_page = chunk["module"] == "builtins" or (
            chunk.get("source_version") == "3.12"
            and chunk["module"] in {"functions", "exceptions", "stdtypes", "constants"})
        if QUALIFIED_NAME.fullmatch(anchor) or (builtin_page and re.fullmatch(r"[A-Za-z_]\w*", anchor)):
            sections.setdefault(anchor, set()).add(index)
            if "." not in anchor:
                sections.setdefault("builtins." + anchor, set()).add(index)
    for symbol, indices in (symbol_sections or {}).items():
        sections.setdefault(symbol, set()).update(indices)
    # A short spelling is safe only if it maps to the same qualified name
    # across all versions that document it.
    aliases = {}
    for anchor in sections:
        parts = anchor.split(".")
        for start in range(1, len(parts)):
            aliases.setdefault(".".join(parts[start:]), set()).add(anchor)
    for alias, anchors in aliases.items():
        if len(anchors) == 1:
            sections.setdefault(alias, sections[next(iter(anchors))])
    return sections


def exact_api_name(question):
    match = _EXACT_API_QUERY.fullmatch(question.strip())
    return match["symbol"] if match else None


def exact_api_passages(index, symbol, versions):
    """Return current documentation by version, or defer unresolved short queries."""
    indices = index.api_sections.get(symbol)
    if indices is None and "." not in symbol:
        # An unresolved bare word can be a module, a topic or a shared method name.
        return None
    passages = {version: [] for version in versions}
    if not indices:
        return passages
    focus = set().union(*(focus for name, focus in index.symbol_focus.items()
                          if index.api_sections.get(name) is indices))
    for position in sorted(indices, key=lambda i: (i not in focus, i)):
        chunk = index.chunks[position]
        rows = passages.get(chunk["source_version"])
        if rows is not None and len(rows) < 5 and chunk["evidence_role"] == "ordinary":
            rows.append(dict(chunk))
    return passages


def validate_document_chunks(chunks, meta):
    chunk_ids = [chunk.get("chunk_id") for chunk in chunks]
    if not chunk_ids or chunk_ids != meta.get("chunk_ids"):
        raise DataError("Lệch danh sách chunk_id của chỉ mục.")
    for chunk in chunks:
        validate_chunk(chunk)
    if len(set(chunk_ids)) != len(chunk_ids):
        raise DataError("Trùng chunk_id trong chỉ mục.")


def load_document_index(root):
    root = Path(root)
    chunks_path, meta_path, *symbol_files = document_index_files(root)
    if not chunks_path.is_file() or not meta_path.is_file():
        raise DataError("Chưa có corpus/chỉ mục văn bản. Cần chunks.jsonl và index/meta.json.")
    meta = read_json(meta_path)
    if (not isinstance(meta, dict) or meta.get("corpus_version") != digest({
            key: value for key, value in meta.items() if key != "corpus_version"})):
        raise DataError("Metadata chỉ mục không nhất quán")
    if file_hash(chunks_path) != meta.get("chunks_sha256"):
        raise DataError("Dữ liệu/chỉ mục đã đổi: " + CHUNKS_PATH)
    chunks = read_jsonl(chunks_path)
    validate_document_chunks(chunks, meta)
    symbols, focus, version = load_symbol_map(root, chunks, meta) if symbol_files else ({}, {}, None)
    return DocumentIndex(chunks, meta, api_sections(chunks, symbols), focus, version)
