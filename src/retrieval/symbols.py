"""Source-backed symbol spans over immutable, already embedded chunks."""
from collections import defaultdict
import re
from pathlib import Path
from urllib.parse import urlsplit

from .chunk import document_blocks
from ..core.common import source_path
from ..core.common import DataError, digest, file_hash, read_json, read_jsonl, write_json


SYMBOL = re.compile(r"[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*")
MAP_PATH = "data/corpus/index/api_symbols.json"
MAP_INPUTS = (("data/corpus/manifest.json", "manifest_sha256"), ("data/corpus/parents.jsonl", "parents_sha256"))


def page_symbols(content, source, parents):
    blocks = list(document_blocks(content, source))
    offsets, rendered, spans = {}, defaultdict(list), {}
    for block in blocks:
        anchor = block["anchor"]
        parent = parents.get((source["source_id"], anchor))
        if parent is None:
            raise DataError("Thiếu parent cho ánh xạ API: " + anchor)
        start = offsets.get(anchor, 0)
        spans[id(block["tag"])] = {"parent_id": parent["parent_id"], "start": start, "end": start + len(block["text"])}
        rendered[anchor].append(block["text"])
        offsets[anchor] = start + len(block["text"]) + 2
    for anchor, values in rendered.items():
        if "\n\n".join(values) != parents[source["source_id"], anchor]["text"]:
            raise DataError("Văn bản HTML không khớp parent đã lập chỉ mục: " + anchor)
    entries = {}

    def add(symbol, kind, definition_anchor, selected):
        if not SYMBOL.fullmatch(symbol):
            return
        key = symbol, kind, definition_anchor
        entry = entries.setdefault(key, {"symbol": symbol, "kind": kind,
            "source_id": source["source_id"], "source_version": source["source_version"],
            "source_sha256": source["sha256"],
            "definition_url": source["final_url"].split("#")[0] + "#" + definition_anchor, "spans": []})
        for span in selected:
            if span not in entry["spans"]:
                entry["spans"].append(span)

    for block in blocks:
        tag, span = block["tag"], spans[id(block["tag"])]
        owner = tag.find_parent("dl", class_=re.compile(r"\b(?:py|c)\b"))
        if owner is not None:
            for signature in owner.find_all("dt", recursive=False):
                symbol = signature.get("id", "")
                if "." in symbol:
                    add(symbol, "c_signature" if "c" in owner.get("class", []) else "signature_alias", symbol, [span])

        # Some older pages document a constructor via a local role and a
        # qualified example, without a definition anchor. Require both.
        if tag.name == "p":
            parent_text = parents[source["source_id"], block["anchor"]]["text"]
            for code in tag.select("code.xref.py-func"):
                if code.find_parent("a") is not None:
                    continue
                call = re.fullmatch(r"([A-Za-z_]\w*)\(\)", code.get_text("", strip=True))
                if not call:
                    continue
                symbol = source["module"] + "." + call[1]
                qualified = re.compile(r"(?<![\w.])" + re.escape(symbol) + r"\s*\(")
                if qualified.search(parent_text):
                    selected = [span] + [spans[id(b["tag"])] for b in blocks
                        if b["anchor"] == block["anchor"] and qualified.search(b["text"])]
                    add(symbol, "inline_constructor", block["anchor"], selected)

        # A method table belongs to a class only when its own documentation
        # explicitly says it implements those operations and links that table.
        if tag.name != "p" or owner is None or "class" not in owner.get("class", []):
            continue
        if not re.search(r"\bimplement\w*\b.*\boperations\b", block["text"], re.IGNORECASE | re.DOTALL):
            continue
        signature = owner.find("dt", recursive=False)
        class_name = signature.get("id", "") if signature else ""
        if not SYMBOL.fullmatch(class_name):
            continue
        document = tag
        while document.parent is not None:
            document = document.parent
        for link in tag.select("a[href]"):
            target = urlsplit(link["href"])
            if target.path or target.netloc or target.scheme or not target.fragment:
                continue
            section = document.find(id=target.fragment)
            if section is None:
                continue
            if section.name != "section":
                section = section.find_parent("section")
            if section is None:
                continue
            for row in section.select("table tbody tr"):
                cells = row.find_all("td", recursive=False)
                if not cells or id(row) not in spans:
                    continue
                operation = cells[0].get_text("", strip=True)
                for method in re.findall(r"\b[A-Za-z_]\w*\.([A-Za-z_]\w*)\s*\(", operation):
                    add(class_name + "." + method, "table_operation", section.get("id", target.fragment), [spans[id(row)], span])
    return list(entries.values())


def build_symbol_map(root):
    root = Path(root)
    manifest = read_json(root / "data/corpus/manifest.json")
    parents = {(p["source_id"], urlsplit(p["url"]).fragment): p for p in read_jsonl(root / "data/corpus/parents.jsonl")}
    chunks = read_jsonl(root / "data/corpus/chunks.jsonl")
    index = read_json(root / "data/corpus/index/meta.json")
    if file_hash(root / "data/corpus/chunks.jsonl") != index["chunks_sha256"]:
        raise DataError("Chunks đã đổi sau lập chỉ mục")
    available = {(c["source_version"], urlsplit(c["url"]).fragment) for c in chunks}
    entries = []
    for number, source in enumerate(manifest, 1):
        path = root / source_path(source["local_path"])
        if file_hash(path) != source["sha256"]:
            raise DataError("HTML không khớp manifest: " + source["source_id"])
        for entry in page_symbols(path.read_bytes(), source, parents):
            # Exact existing anchors take precedence; this map fills omissions.
            if (entry["source_version"], entry["symbol"]) not in available:
                entries.append(entry)
        if number % 100 == 0:
            print({"pages": number, "symbol_entries": len(entries)}, flush=True)
    data = {"format": 1, "base_corpus_version": index["corpus_version"],
            "chunks_sha256": index["chunks_sha256"], "parents_sha256": file_hash(root / "data/corpus/parents.jsonl"),
            "manifest_sha256": file_hash(root / "data/corpus/manifest.json"), "entries": entries}
    data["map_version"] = digest(data)
    # Validate all references before publishing the optional map.
    resolve_symbol_map(data, chunks, index)
    write_json(root / MAP_PATH, data)
    return data


def load_symbol_map(root, chunks, index):
    data = read_json(root / MAP_PATH)
    for relative, key in MAP_INPUTS:
        if file_hash(root / relative) != data.get(key):
            raise DataError("Nguồn ánh xạ API đã đổi; chạy scripts.build.build_symbol_map")
    sections, focus = resolve_symbol_map(data, chunks, index, with_focus=True)
    return sections, focus, data["map_version"]


def resolve_symbol_map(data, chunks, index, with_focus=False):
    if (data.get("format") != 1 or data.get("base_corpus_version") != index["corpus_version"]
            or data.get("chunks_sha256") != index["chunks_sha256"]
            or data.get("map_version") != digest({k: v for k, v in data.items() if k != "map_version"})):
        raise DataError("Ánh xạ API không khớp chỉ mục; chạy scripts.build.build_symbol_map")
    by_parent = defaultdict(list)
    for i, chunk in enumerate(chunks):
        if chunk["evidence_role"] == "ordinary" and chunk.get("parent_start") is not None:
            by_parent[chunk["parent_id"]].append(i)
    sections = defaultdict(set)
    focus = defaultdict(set)
    for entry in data["entries"]:
        if not isinstance(entry.get("symbol"), str) or not SYMBOL.fullmatch(entry["symbol"]) or not entry.get("spans"):
            raise DataError("Mục ánh xạ API không hợp lệ")
        focus_count = 1 if entry["kind"] == "signature_alias" else 2
        for position, span in enumerate(entry["spans"]):
            start, end = span["start"], span["end"]
            candidates = by_parent.get(span["parent_id"], [])
            if (type(start) is not int or type(end) is not int or start < 0 or start >= end
                    or not candidates or end > max(chunks[i]["parent_end"] for i in candidates)):
                raise DataError("Khoảng văn bản ánh xạ API không hợp lệ")
            overlapping = [i for i in candidates if chunks[i]["parent_start"] < end and chunks[i]["parent_end"] > start]
            for i in overlapping:
                c = chunks[i]
                if any(c[k] != entry[k] for k in ("source_id", "source_version", "source_sha256")):
                    raise DataError("Ánh xạ API trộn nguồn hoặc phiên bản")
                if urlsplit(c["url"])._replace(fragment="") != urlsplit(entry["definition_url"])._replace(fragment=""):
                    raise DataError("URL ánh xạ API không khớp nguồn")
            if not overlapping:
                raise DataError("Ánh xạ API không có đoạn hỗ trợ")
            sections[entry["symbol"]].update(overlapping)
            if position < focus_count:
                focus[entry["symbol"]].update(overlapping)
    return (dict(sections), dict(focus)) if with_focus else dict(sections)
