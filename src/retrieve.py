"""Normalized vector search, filtering BEFORE top-k, strict index alignment."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

import numpy as np

from .common import ROOT, DataError, digest, file_hash, load_config, read_json, read_jsonl, write_json
from .evidence import chunk_body
from .generate import evidence_for_prompt
from .version_policy import eligible, prepare, validate_chunk


# Python documentation uses case-sensitive qualified names as anchor IDs.
QUALIFIED_NAME = re.compile(r"\b[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)+\b")
QUERY_SYMBOL = re.compile(r"(?<![\w.])[A-Za-z_]\w*(?:(?:\.[A-Za-z_]\w*)+|(?=\s*\())")
BARE_SYMBOL = re.compile(r"(?<![\w.])[A-Za-z_]\w*(?![\w.])")
VERSION_PREFIX = re.compile(
    r"^(?:So sánh\s+)?Python\s+3\.\d+(?:\s+(?:và|and)\s+(?:Python\s+)?3\.\d+)?\s*:\s*",
    re.IGNORECASE,
)
INPUT_ORIGIN = re.compile(
    r"\b(?:định dạng|chuỗi|giá trị|đầu ra)\s+do\s+|"
    r"\b(?:formats?|strings?|values?|output)\s+(?:produced|returned|emitted|generated)\s+by\s+",
    re.IGNORECASE,
)
INPUT_SCOPE_QUESTION = re.compile(
    r"\b(?:phạm vi (?:hỗ trợ|định dạng|đầu vào)|"
    r"(?:hỗ trợ|chấp nhận|đọc được) (?:những )?(?:định dạng|kiểu đầu vào) nào|"
    r"(?:what|which) (?:input )?formats?\b[^?!;]*\b(?:accept|support))\b",
    re.IGNORECASE,
)
INPUT_RESTRICTION = re.compile(
    r"\b(?:does not support (?:parsing|accepting|reading)|only (?:supports?|accepts?|intended)|"
    r"(?:is|are) not (?:currently )?supported|(?:is|are) limited to)\b", re.IGNORECASE,
)
INPUT_SCOPE_CHANGE = re.compile(
    r"^Changed in version \d+\.\d+(?:\.\d+)?\s*:\s*Previously,?\s+"
    r"[^.!?]*\bonly\s+(?:supported|accepted)\b"
    r"[^.!?]*\b(?:formats?|strings?|values?)\b", re.IGNORECASE,
)
EXAMPLE_START = re.compile(r"\bExamples?\s*:|```", re.IGNORECASE)


def question_parts(question, names):
    """Separate requested facts without treating the version list as a fact."""
    body = VERSION_PREFIX.sub("", question)
    body = re.sub(r"Nêu riêng từng phiên bản\.?", "", body, flags=re.IGNORECASE)
    for name in names:
        body = re.sub(r"(?<![\w.])" + re.escape(name) + r"(?![\w.])", "", body)
    body = re.sub(r"^\s*với\s*,?\s*", "", body, flags=re.IGNORECASE)
    parts = [part.strip(" ,:.?") for part in re.split(r"\s+(?:và|and|còn)\s+|[;?]\s*", body, flags=re.IGNORECASE)]
    parts = list(dict.fromkeys(part for part in parts if len(part.split()) >= 3))
    # A bounded number of local embeddings; no generated query or external call.
    # The API is already fixed by the section filter. Repeating its name in
    # every subquery lets shared signatures overwhelm the requested fact.
    return parts[:4] if len(parts) > 1 else []


def primary_scope_api(question, names):
    """Find the subject of a question about the range of accepted inputs."""
    if not names or not QUALIFIED_NAME.fullmatch(names[0]):
        return None
    body = VERSION_PREFIX.sub("", question).strip()
    clause = re.split(r"[?!;]|\.\s", body, maxsplit=1)[0]
    if len(names) == 1:
        return names[0] if INPUT_SCOPE_QUESTION.search(clause) else None
    subject = re.match(r"(?:với\s+)?`?" + re.escape(names[0]) + r"(?![\w.])", clause)
    if subject:
        origin = INPUT_ORIGIN.search(clause, subject.end())
        if origin and set(QUERY_SYMBOL.findall(clause, origin.end())) & set(names[1:]):
            return names[0]
    return None


def _scope_passages(chunks, candidates, primary):
    """Keep the current definition, explicit restrictions and a relevant change note."""
    matching = [i for i in candidates if (
        (anchor := urlsplit(chunks[i]["url"]).fragment) == primary or anchor.endswith("." + primary)
    ) and chunks[i]["evidence_role"] == "ordinary"]
    lead = next((i for i in matching if chunks[i].get("parent_start") == 0
                 and not chunks[i].get("atomic_version_note")), None)
    if lead is None:
        return []
    definition = chunks[lead]
    same_section = [i for i in matching if chunks[i]["url"] == definition["url"]
                    and chunks[i]["source_id"] == definition["source_id"]
                    and chunks[i]["source_version"] == definition["source_version"]]
    in_order = sorted(
        (i for i in same_section if chunks[i].get("parent_start") is not None
         and chunks[i].get("parent_id") == definition.get("parent_id")
         and not chunks[i].get("atomic_version_note") and i != lead),
        key=lambda i: chunks[i]["parent_start"],
    )
    restriction = next((i for i in in_order if INPUT_RESTRICTION.search(
        EXAMPLE_START.split(chunk_body(chunks[i]), maxsplit=1)[0])), None)
    change = next((i for i in same_section if chunks[i].get("atomic_version_note")
                   and INPUT_SCOPE_CHANGE.match(" ".join(chunk_body(chunks[i]).split()))), None)
    return [i for i in (lead, restriction, change) if i is not None]


def api_sections(chunks, symbol_sections=None):
    sections = {}
    for index, chunk in enumerate(chunks):
        anchor = urlsplit(chunk["url"]).fragment
        if QUALIFIED_NAME.fullmatch(anchor) or (chunk["module"] == "builtins" and re.fullmatch(r"[A-Za-z_]\w*", anchor)):
            sections.setdefault(anchor, set()).add(index)
            if "." not in anchor:
                sections.setdefault("builtins." + anchor, set()).add(index)
    for symbol, indices in (symbol_sections or {}).items():
        sections.setdefault(symbol, set()).update(indices)
    # A short spelling such as wait_for() can identify a section only if
    # all versions that document it use the same fully qualified name.
    aliases = {}
    for anchor in sections:
        parts = anchor.split(".")
        for start in range(1, len(parts)):
            aliases.setdefault(".".join(parts[start:]), set()).add(anchor)
    for alias, anchors in aliases.items():
        if len(anchors) == 1:
            sections.setdefault(alias, sections[next(iter(anchors))])
    return sections


def build_index(root, embedder, batch_size=256, progress=None):
    root = Path(root)
    chunks = read_jsonl(root / "data/chunks.jsonl")
    chunk_meta = read_json(root / "data/chunk_meta.json")
    if chunk_meta["embedding"] != embedder.identity or chunk_meta["chunks_sha256"] != file_hash(root / "data/chunks.jsonl"):
        raise DataError("Mô hình/tokenizer hoặc chunks đã đổi; tạo lại chunks trước")
    for chunk in chunks:
        validate_chunk(chunk)
    if type(batch_size) is not int or batch_size < 1:
        raise DataError("batch_size phải là số nguyên dương")
    vectors = None
    for start in range(0, len(chunks), batch_size):
        batch = chunks[start:start + batch_size]
        encoded = np.asarray(embedder.encode([chunk["text"] for chunk in batch]), dtype=np.float32)
        if encoded.ndim != 2 or encoded.shape[0] != len(batch) or encoded.shape[1] < 1:
            raise DataError("Embedding trả kích thước batch không hợp lệ")
        if vectors is None:
            vectors = np.empty((len(chunks), encoded.shape[1]), dtype=np.float32)
        if encoded.shape[1] != vectors.shape[1]:
            raise DataError("Số chiều embedding thay đổi giữa các batch")
        vectors[start:start + len(batch)] = encoded
        if progress:
            progress(start + len(batch), len(chunks))
    index_folder = root / "data/index"
    index_folder.mkdir(parents=True, exist_ok=True)
    np.save(index_folder / "vectors.npy", vectors, allow_pickle=False)
    meta = {"chunks_sha256": file_hash(root / "data/chunks.jsonl"),
            "vectors_sha256": file_hash(index_folder / "vectors.npy"), "embedding": embedder.identity,
            "chunk_ids": [chunk["chunk_id"] for chunk in chunks], "shape": list(vectors.shape)}
    meta["corpus_version"] = digest(meta)
    write_json(index_folder / "meta.json", meta)
    return meta


def validate_index_data(chunks, vectors, meta):
    chunk_ids = [chunk["chunk_id"] for chunk in chunks]
    if (not chunks or len(set(chunk_ids)) != len(chunk_ids) or chunk_ids != meta["chunk_ids"]
            or vectors.ndim != 2 or vectors.shape[0] != len(chunks)
            or list(vectors.shape) != meta["shape"]):
        raise DataError("Lệch ánh xạ vector và chunk_id; dựng lại chỉ mục")
    if not np.all(np.isfinite(vectors)) or not np.allclose(np.linalg.norm(vectors, axis=1), 1, atol=1e-4):
        raise DataError("Vector phải hữu hạn và đã chuẩn hóa")
    for chunk in chunks:
        validate_chunk(chunk)


class Retriever:
    def __init__(self, chunks, vectors, embedder, meta, config, symbol_sections=None, symbol_map_version=None, symbol_focus=None):
        self.chunks, self.vectors, self.embedder = chunks, np.asarray(vectors), embedder
        self.meta, self.config = meta, config
        validate_index_data(chunks, self.vectors, meta)
        self.corpus_version = meta["corpus_version"]
        self.symbol_map_version = symbol_map_version
        if symbol_map_version:
            self.corpus_version = digest({"base_corpus_version": self.corpus_version, "symbol_map_version": symbol_map_version})
        self.ranking = config.get("retrieval_ranking", "cosine")
        if self.ranking not in ("cosine", "api_anchor", "api_anchor_context"):
            raise DataError("Kiểu xếp hạng truy xuất không hợp lệ")
        self.api_sections = api_sections(chunks, symbol_sections) if self.ranking != "cosine" else {}
        self.symbol_focus = {}
        for symbol, indices in (symbol_focus or {}).items():
            parts = symbol.split(".")
            for start in range(len(parts)):
                alias = ".".join(parts[start:])
                if alias in self.api_sections and self.api_sections[alias] is self.api_sections.get(symbol):
                    self.symbol_focus.setdefault(alias, set()).update(indices)
        self.continuations = {}
        self.preceding = {}
        if self.ranking == "api_anchor_context":
            offsets = {(c["url"], c["parent_id"], c["parent_start"]): i for i, c in enumerate(chunks)
                       if c["evidence_role"] == "ordinary" and c.get("parent_start") is not None}
            for i, c in enumerate(chunks):
                tail = chunk_body(c).rstrip()[-1:]
                if c["evidence_role"] != "ordinary" or not tail or not (tail.isalnum() or tail in ",:"):
                    continue
                following = offsets.get((c["url"], c.get("parent_id"), c.get("parent_end")))
                if following is not None:
                    # Use offsets: prefixes may also repeat version notes.
                    body = chunk_body(chunks[following]).lstrip()
                    if body[:1].islower():
                        self.continuations[i] = following
                        self.preceding[following] = i

    @classmethod
    def load(cls, root, embedder, config):
        root = Path(root)
        meta = read_json(root / "data/index/meta.json")
        for path, key in (("data/chunks.jsonl", "chunks_sha256"), ("data/index/vectors.npy", "vectors_sha256")):
            if file_hash(root / path) != meta[key]:
                raise DataError("Dữ liệu/chỉ mục đã đổi: " + path)
        if meta["embedding"] != embedder.identity:
            raise DataError("Mô hình hoặc tokenizer khác lúc lập chỉ mục")
        if meta["corpus_version"] != digest({k: v for k, v in meta.items() if k != "corpus_version"}):
            raise DataError("Metadata chỉ mục không nhất quán")
        chunks = read_jsonl(root / "data/chunks.jsonl")
        symbols, symbol_version, symbol_focus = None, None, None
        from .symbols import MAP_PATH, load_symbol_map
        if (root / MAP_PATH).is_file():
            symbols, symbol_focus, symbol_version = load_symbol_map(root, chunks, meta)
        return cls(chunks, np.load(root / "data/index/vectors.npy", allow_pickle=False), embedder, meta, config,
                   symbol_sections=symbols, symbol_map_version=symbol_version, symbol_focus=symbol_focus)

    def search(self, question, versions, mode):
        names = QUERY_SYMBOL.findall(question)
        if not names and self.ranking == "api_anchor_context":
            # Unique short names are indexed by api_sections. Qualified names
            # and explicit calls take precedence over words such as parameters.
            names = BARE_SYMBOL.findall(question)
        names = dict.fromkeys(names)
        matching_names = [name for name in names if name in self.api_sections]
        matching_sections = [self.api_sections[name] for name in matching_names]
        primary = primary_scope_api(question, matching_names) if self.ranking == "api_anchor_context" else None
        parts = question_parts(question, matching_names) if (
            self.ranking == "api_anchor_context" and matching_sections) else []
        query_vectors = np.asarray(self.embedder.encode([question] + parts))
        if (query_vectors.shape != (1 + len(parts), self.vectors.shape[1])
                or not np.all(np.isfinite(query_vectors))
                or not np.allclose(np.linalg.norm(query_vectors, axis=1), 1, atol=1e-4)):
            raise DataError("Vector câu hỏi sai số chiều hoặc không chuẩn hóa")
        scores = self.vectors @ query_vectors.T
        similarity_scores = scores[:, 0]

        def ranked(indices, top_k):
            ordered = sorted(indices, key=lambda i: (-float(similarity_scores[i]), i))
            if not matching_sections:
                return ordered[:top_k]
            # Reserve up to two passages per named API. Take one from each
            # section first so a comparison can retrieve both definitions.
            per_api = [[i for i in ordered if i in section] for section in matching_sections]
            # A reviewed historical event may be the only evidence for the
            # requested older version. Reserve one passage per API before
            # ordinary subquery winners, definitions, and related constants.
            historical = [next((i for i in section if self.chunks[i]["evidence_role"] == "history_note"
                                and any(eligible(self.chunks[i], v) for v in versions)), None)
                          for section in per_api] if self.ranking == "api_anchor_context" else []
            history_order = list(dict.fromkeys(i for i in historical if i is not None))
            # A deprecation paragraph describes a lifecycle transition, not
            # necessarily current behavior. Keep its own definition's opening
            # alongside it; never substitute another version's opening.
            lifecycle_order = []
            if self.ranking == "api_anchor_context":
                for section in per_api:
                    parents = {self.chunks[i].get("parent_id") for i in section
                               if "Deprecated since version" in self.chunks[i]["text"]
                               and self.chunks[i].get("parent_id")}
                    lifecycle_order.extend(i for i in sorted(section)
                        if self.chunks[i].get("parent_id") in parents
                        and self.chunks[i].get("parent_start") == 0
                        and self.chunks[i]["evidence_role"] == "ordinary"
                        and not self.chunks[i].get("atomic_version_note"))
            definition_order = _scope_passages(self.chunks, per_api[0], primary) if primary else []
            # Mapped definitions need their subject/description (or the table's
            # applicability proof), even when signatures and examples score lower.
            focused = [[i for i in sorted(self.symbol_focus.get(name, set())) if i in indices]
                       for name in matching_names]
            focus_order = [section[rank] for rank in range(max(map(len, focused), default=0))
                           for section in focused if rank < len(section)]
            if parts:
                # Give each requested fact a source before filling by whole-query
                # similarity. History notes cannot replace ordinary API behavior.
                seeds = []
                ordinary_sections = [[i for i in section if self.chunks[i]["evidence_role"] == "ordinary"
                                      and not self.chunks[i].get("atomic_version_note")]
                                     for section in per_api]
                for part in range(1, len(parts) + 1):
                    literals = re.findall(r"\b([A-Za-z_]\w*)\s*=\s*([A-Za-z_]\w*|\d+)\b", parts[part - 1])
                    def fact_score(i):
                        body = chunk_body(self.chunks[i])
                        # A parameter/value constraint should beat an example
                        # mentioning only the parameter's name.
                        matches = sum(bool(re.search(r"\b" + re.escape(key) + r"\b[^.\n]{0,40}\b" + re.escape(value) + r"\b", body))
                                      for key, value in literals)
                        return matches, float(scores[i, part]), -i
                    for ordinary in ordinary_sections:
                        if ordinary:
                            seeds.append(max(ordinary, key=fact_score))
                preferred = list(dict.fromkeys(history_order + lifecycle_order + definition_order + focus_order + seeds))
                # Keep the beginning of the definition as a fallback for
                # abstract subquestions whose cross-language scores are weak.
                # Reserve room for the fact-specific passages within top-k.
                lead_count = min(3, max(0, top_k // len(per_api) - len(parts)))
                leads = [sorted(section)[:lead_count] for section in ordinary_sections]
                preferred.extend(section[rank] for rank in range(lead_count)
                                 for section in leads if rank < len(section))
                for seed in seeds:
                    preferred.extend(i for i in (self.preceding.get(seed), self.continuations.get(seed))
                                     if i is not None and i in indices)
                preferred.extend(section[rank] for rank in range(max(map(len, per_api), default=0))
                                 for section in per_api if rank < len(section))
                return list(dict.fromkeys(preferred + ordered))[:top_k]
            preferred = history_order + lifecycle_order + definition_order + focus_order
            preferred.extend(section[rank] for rank in range(2) for section in per_api if rank < len(section))
            for section in per_api:
                if section:
                    for neighbor in (self.preceding.get(section[0]), self.continuations.get(section[0])):
                        if neighbor is not None and neighbor in indices:
                            preferred.append(neighbor)
            if self.ranking == "api_anchor_context":
                # Fill the remaining slots from the named APIs before unrelated
                # sections. Interleave APIs so the first one cannot take all slots.
                remaining = [section[rank] for rank in range(2, max(map(len, per_api), default=0))
                             for section in per_api if rank < len(section)]
                preferred.extend(remaining)
            return list(dict.fromkeys(preferred + ordered))[:top_k]

        if mode == "A":
            selected_indices = ranked(range(len(self.chunks)), 5 * len(versions))
        elif mode in ("B", "C"):
            ranked_by_version = [
                ranked([chunk_index for chunk_index, chunk in enumerate(self.chunks)
                        if eligible(chunk, version)], 5)
                for version in versions
            ]
            # Round-robin gives both versions a fair chance under the shared budget.
            selected_indices = []
            for rank in range(5):
                for version_indices in ranked_by_version:
                    if rank < len(version_indices) and version_indices[rank] not in selected_indices:
                        selected_indices.append(version_indices[rank])
        else:
            raise DataError("Chế độ truy xuất không hợp lệ")
        context_token_limit = self.config["context_tokens_single" if len(versions) == 1 else "context_tokens_compare"]
        evidence = []
        prompt_evidence = []
        for chunk_index in selected_indices:
            item = dict(self.chunks[chunk_index], score=float(similarity_scores[chunk_index]))
            # Budget counts all serialized evidence (incl. metadata), using the same
            # embedding tokenizer for A/B. It is NOT the provider's billing tokenizer.
            prompt_item = evidence_for_prompt([item])[0]
            serialized = json.dumps(prompt_evidence + [prompt_item], ensure_ascii=False)
            if self.embedder.token_count(serialized) <= context_token_limit:
                evidence.append(item)
                prompt_evidence.append(prompt_item)
        return evidence


def lookup_sources(question, versions, mode, get_retriever):
    request = prepare(question, versions, mode)
    evidence = []
    if request["status"] == "ready":
        evidence = get_retriever().search(question, request["versions"], mode)
    return {**request, "question": question, "evidence": evidence}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--query")
    parser.add_argument("--version", nargs="+", default=["3.11"])
    parser.add_argument("--mode", choices=["A", "B"], default="B")
    args = parser.parse_args()
    from .embedding import SentenceEmbedder
    config = load_config()
    if args.query is not None:
        result = lookup_sources(args.query, args.version, args.mode,
                                lambda: Retriever.load(ROOT, SentenceEmbedder(config), config))
        print(json.dumps(result["evidence"], ensure_ascii=False, indent=2)
              if result["status"] == "ready" else result["message"])
    else:
        meta = build_index(ROOT, SentenceEmbedder(config))
        print(json.dumps({"shape": meta["shape"], "embedding": meta["embedding"],
                          "corpus_version": meta["corpus_version"], "metadata": "data/index/meta.json"}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
