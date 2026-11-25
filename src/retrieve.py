"""Normalized vector search, filtering BEFORE top-k, strict index alignment."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

import numpy as np

from .common import ROOT, DataError, digest, file_hash, load_config, read_json, read_jsonl, write_json
from .generate import evidence_for_prompt
from .version_policy import eligible, prepare, validate_chunk


# Python documentation uses case-sensitive qualified names as anchor IDs.
QUALIFIED_NAME = re.compile(r"\b[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)+\b")
QUERY_SYMBOL = re.compile(r"(?<![\w.])[A-Za-z_]\w*(?:(?:\.[A-Za-z_]\w*)+|(?=\s*\())")
BARE_SYMBOL = re.compile(r"(?<![\w.])[A-Za-z_]\w*(?![\w.])")


def api_sections(chunks):
    sections = {}
    for index, chunk in enumerate(chunks):
        anchor = urlsplit(chunk["url"]).fragment
        if QUALIFIED_NAME.fullmatch(anchor):
            sections.setdefault(anchor, set()).add(index)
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


def build_index(root, embedder):
    root = Path(root)
    chunks = read_jsonl(root / "data/chunks.jsonl")
    chunk_meta = read_json(root / "data/chunk_meta.json")
    if chunk_meta["embedding"] != embedder.identity or chunk_meta["chunks_sha256"] != file_hash(root / "data/chunks.jsonl"):
        raise DataError("Mô hình/tokenizer hoặc chunks đã đổi; tạo lại chunks trước")
    for chunk in chunks:
        validate_chunk(chunk)
    vectors = np.asarray(embedder.encode([chunk["text"] for chunk in chunks]), dtype=np.float32)
    index_folder = root / "data/index"
    index_folder.mkdir(parents=True, exist_ok=True)
    np.save(index_folder / "vectors.npy", vectors, allow_pickle=False)
    meta = {"chunks_sha256": file_hash(root / "data/chunks.jsonl"),
            "vectors_sha256": file_hash(index_folder / "vectors.npy"), "embedding": embedder.identity,
            "chunk_ids": [chunk["chunk_id"] for chunk in chunks], "shape": list(vectors.shape)}
    meta["corpus_version"] = digest(meta)
    write_json(index_folder / "meta.json", meta)
    return meta


class Retriever:
    def __init__(self, chunks, vectors, embedder, meta, config):
        self.chunks, self.vectors, self.embedder = chunks, np.asarray(vectors), embedder
        self.meta, self.config = meta, config
        chunk_ids = [chunk["chunk_id"] for chunk in chunks]
        if (not chunks or len(set(chunk_ids)) != len(chunk_ids) or chunk_ids != meta["chunk_ids"]
                or self.vectors.ndim != 2 or self.vectors.shape[0] != len(chunks)
                or list(self.vectors.shape) != meta["shape"]):
            raise DataError("Lệch ánh xạ vector và chunk_id; dựng lại chỉ mục")
        if not np.all(np.isfinite(self.vectors)) or not np.allclose(np.linalg.norm(self.vectors, axis=1), 1, atol=1e-4):
            raise DataError("Vector phải hữu hạn và đã chuẩn hóa")
        for chunk in chunks:
            validate_chunk(chunk)
        self.corpus_version = meta["corpus_version"]
        self.ranking = config.get("retrieval_ranking", "cosine")
        if self.ranking not in ("cosine", "api_anchor", "api_anchor_context"):
            raise DataError("Kiểu xếp hạng truy xuất không hợp lệ")
        self.api_sections = api_sections(chunks) if self.ranking != "cosine" else {}
        self.continuations = {}
        if self.ranking == "api_anchor_context":
            offsets = {(c["url"], c["parent_id"], c["parent_start"]): i for i, c in enumerate(chunks)
                       if c["evidence_role"] == "ordinary" and c.get("parent_start") is not None}
            for i, c in enumerate(chunks):
                if c["evidence_role"] != "ordinary" or not c["text"].rstrip()[-1:].isalnum():
                    continue
                following = offsets.get((c["url"], c.get("parent_id"), c.get("parent_end")))
                if following is not None:
                    # The first line repeats the section title on every split.
                    body = chunks[following]["text"].partition("\n")[2].lstrip()
                    if body[:1].islower():
                        self.continuations[i] = following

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
        return cls(read_jsonl(root / "data/chunks.jsonl"), np.load(root / "data/index/vectors.npy", allow_pickle=False), embedder, meta, config)

    def search(self, question, versions, mode):
        query_vector = np.asarray(self.embedder.encode([question])[0])
        if (query_vector.shape != self.vectors.shape[1:]
                or not np.all(np.isfinite(query_vector))
                or not np.isclose(np.linalg.norm(query_vector), 1, atol=1e-4)):
            raise DataError("Vector câu hỏi sai số chiều hoặc không chuẩn hóa")
        similarity_scores = self.vectors @ query_vector

        names = QUERY_SYMBOL.findall(question)
        if not names and self.ranking == "api_anchor_context":
            # Unique short names are indexed by api_sections. Qualified names
            # and explicit calls take precedence over words such as parameters.
            names = BARE_SYMBOL.findall(question)
        names = dict.fromkeys(names)
        matching_sections = [self.api_sections[name] for name in names if name in self.api_sections]

        def ranked(indices, top_k):
            ordered = sorted(indices, key=lambda i: (-float(similarity_scores[i]), i))
            if not matching_sections:
                return ordered[:top_k]
            # Reserve up to two passages per named API. Take one from each
            # section first so a comparison can retrieve both definitions.
            per_api = [[i for i in ordered if i in section] for section in matching_sections]
            preferred = [section[rank] for rank in range(2) for section in per_api if rank < len(section)]
            for section in per_api:
                if section and section[0] in self.continuations:
                    following = self.continuations[section[0]]
                    if following in indices:
                        preferred.append(following)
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
