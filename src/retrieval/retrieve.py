"""Normalized vector search, filtering BEFORE top-k, strict index alignment."""
from __future__ import annotations

import argparse
from collections import Counter
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

import numpy as np

from ..core.common import ROOT, VERSIONS, DataError, digest, file_hash, load_config, read_json, read_jsonl, write_json
from .document_index import (QUALIFIED_NAME, api_sections, exact_api_name, exact_api_passages, load_document_index,
                             validate_document_chunks)
from ..verification.evidence import PassageNeighbors, adjacent_passages, chunk_body
from .fact_ranking import FactIndex, fact_terms
from .api_discovery import DefinitionIndex, discovery_terms
from .api_candidates import APICandidates
from .passage_reranker import rerank
from .cross_encoder import LocalCrossEncoder
from .vi_accents import AccentRestorer
from .accent_dictionary import restore_hybrid
from .semantic_api import SemanticAPI
from ..generation.generate import evidence_for_prompt
from .keyword_index import CANDIDATE_COUNT, KeywordIndex, reciprocal_rank_fusion
from .query_terms import (QUERY_EXPANSION_CONFIG, VI_API_HINTS, VI_HYBRID, VI_HYBRID_CONTEXT, VI_TECHNICAL_TERMS,
                          VI_DEFINITION_COMPARE, VI_SECTION_COMPARE, clause_api_hints, comparison_clauses,
                          VI_TYPED_COMPARE, VI_HYBRID_V2, VI_HYBRID_FACTS, VI_DISCOVERY, VI_E5, VI_E5_FALLBACK,
                          VI_COVERAGE, VI_CONTIGUOUS, VI_ACCENTS, VI_ACCENTS_HYBRID, VI_BEHAVIOR, VI_DETAIL, VI_SPARSE, VI_FUSION, VI_RERANK, VI_CROSS, VI_TRANSLATE, vietnamese_concepts,
                          definition_terms, english_keyword_terms, operation_cues,
                          expand_vietnamese_query, comparison_api_pair, described_section, behavior_phrases,
                          section_facets, affix_source_facets, answer_source_facets)
from ..core.version_policy import eligible, prepare, validate_chunk
from .vi_translation import LocalTranslator, translatable, english_terms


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


def question_parts(question, names, *, descriptive=False):
    """Separate requested facts without treating the version list as a fact."""
    body = VERSION_PREFIX.sub("", question)
    body = re.sub(r"Nêu riêng từng phiên bản\.?", "", body, flags=re.IGNORECASE)
    for name in names:
        body = re.sub(r"(?<![\w.])" + re.escape(name) + r"(?![\w.])", "", body)
    body = re.sub(r"^\s*với\s*,?\s*", "", body, flags=re.IGNORECASE)
    separator = r"\s+(?:và|and|còn)\s+|[;?]\s*"
    if descriptive:
        separator += r"|\.\s+"
    parts = [part.strip(" ,:.?") for part in re.split(separator, body, flags=re.IGNORECASE)]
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


def build_index(root, embedder, batch_size=256, progress=None):
    root = Path(root)
    chunks = read_jsonl(root / "data/corpus/chunks.jsonl")
    chunk_meta = read_json(root / "data/corpus/chunk_meta.json")
    if chunk_meta["embedding"] != embedder.identity or chunk_meta["chunks_sha256"] != file_hash(root / "data/corpus/chunks.jsonl"):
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
    index_folder = root / "data/corpus/index"
    index_folder.mkdir(parents=True, exist_ok=True)
    np.save(index_folder / "vectors.npy", vectors, allow_pickle=False)
    meta = {"chunks_sha256": file_hash(root / "data/corpus/chunks.jsonl"),
            "vectors_sha256": file_hash(index_folder / "vectors.npy"), "embedding": embedder.identity,
            "chunk_ids": [chunk["chunk_id"] for chunk in chunks], "shape": list(vectors.shape)}
    meta["corpus_version"] = digest(meta)
    write_json(index_folder / "meta.json", meta)
    return meta


def validate_index_data(chunks, vectors, meta):
    validate_document_chunks(chunks, meta)
    if vectors.ndim != 2 or vectors.shape[0] != len(chunks) or list(vectors.shape) != meta["shape"]:
        raise DataError("Lệch ánh xạ vector và chunk_id; dựng lại chỉ mục")
    if not np.all(np.isfinite(vectors)) or not np.allclose(np.linalg.norm(vectors, axis=1), 1, atol=1e-4):
        raise DataError("Vector phải hữu hạn và đã chuẩn hóa")


def _top_by_similarity(scores, indices, count):
    if count <= 0:
        return []
    if len(indices) > count:
        candidates = scores[indices]
        cutoff_position = len(indices) - count
        cutoff = np.partition(candidates, cutoff_position)[cutoff_position]
        above = indices[candidates > cutoff]
        # Indices arrive in corpus order, which is also the tie-break order.
        tied = indices[candidates == cutoff][:count - len(above)]
        indices = np.concatenate((above, tied))
    return sorted(indices.tolist(), key=lambda i: (-float(scores[i]), i))


def _hybrid_context(chunks, base, original, allowed):
    """Rescue vector hits in a section also found by hybrid search."""
    sections = {(chunks[i]["url"], chunks[i].get("parent_id")) for i in base}
    shared = [i for i in original if i not in base and chunks[i].get("parent_id")
              and (chunks[i]["url"], chunks[i]["parent_id"]) in sections]
    # Protect one slot even when the context only fits the first five passages.
    ranked = list(dict.fromkeys(base[:-1] + shared[:1] + base[-1:]))
    neighbors = []
    for i in base:
        for j in (i + 1, i - 1):
            if not 0 <= j < len(chunks) or not allowed(j) or j in ranked:
                continue
            other = chunks[j]
            if (other["evidence_role"] == "ordinary" and not other.get("atomic_version_note")
                    and adjacent_passages(chunks[min(i, j)], chunks[max(i, j)])):
                neighbors.append(j)
    candidates = list(dict.fromkeys(ranked + shared + neighbors + original))
    return candidates[:len(base)], candidates[len(base):]


class Retriever:
    """Search a validated corpus snapshot. Reload when corpus metadata changes."""

    def __init__(self, chunks, vectors, embedder, meta, config, symbol_sections=None, symbol_map_version=None,
                 symbol_focus=None, *, section_index=None, root=ROOT):
        self.chunks, self.vectors, self.embedder = chunks, np.asarray(vectors), embedder
        self.meta, self.config = meta, config
        validate_index_data(chunks, self.vectors, meta)
        self.all_indices = np.arange(len(chunks))
        self.version_masks = {
            version: np.fromiter((eligible(chunk, version) for chunk in chunks), dtype=bool, count=len(chunks))
            for version in config.get("supported_versions", VERSIONS)
        }
        self.version_indices = {version: np.flatnonzero(mask) for version, mask in self.version_masks.items()}
        self.corpus_version = meta["corpus_version"]
        self.symbol_map_version = symbol_map_version
        if symbol_map_version:
            self.corpus_version = digest({"base_corpus_version": self.corpus_version, "symbol_map_version": symbol_map_version})
        self.ranking = config.get("retrieval_ranking", "cosine")
        if self.ranking not in ("cosine", "api_anchor", "api_anchor_context"):
            raise DataError("Kiểu xếp hạng truy xuất không hợp lệ")
        self.query_expansion = config.get(QUERY_EXPANSION_CONFIG)
        self.accents = AccentRestorer() if self.query_expansion in (VI_ACCENTS, VI_ACCENTS_HYBRID, VI_BEHAVIOR, VI_DETAIL, VI_SPARSE) else None
        self.cross_encoder = LocalCrossEncoder() if self.query_expansion == VI_CROSS else None
        self.neighbors = PassageNeighbors(chunks) if self.query_expansion in (VI_CONTIGUOUS, VI_ACCENTS, VI_ACCENTS_HYBRID, VI_BEHAVIOR, VI_DETAIL, VI_SPARSE, VI_FUSION, VI_RERANK, VI_CROSS) else None
        self.compare_sections = self.query_expansion in (VI_SECTION_COMPARE, VI_DEFINITION_COMPARE, VI_TYPED_COMPARE)
        self.with_context = self.query_expansion == VI_HYBRID_CONTEXT or self.compare_sections
        use_e5 = self.query_expansion in (VI_E5, VI_E5_FALLBACK, VI_FUSION, VI_RERANK, VI_CROSS)
        discover = self.query_expansion in (VI_DISCOVERY, VI_COVERAGE, VI_CONTIGUOUS, VI_ACCENTS, VI_ACCENTS_HYBRID, VI_BEHAVIOR, VI_DETAIL, VI_SPARSE, VI_FUSION, VI_RERANK, VI_CROSS, VI_TRANSLATE) or use_e5
        self.translator = LocalTranslator() if self.query_expansion == VI_TRANSLATE else None
        self.fact_index = FactIndex(chunks) if discover or self.query_expansion == VI_HYBRID_FACTS else None
        self.discovery = DefinitionIndex(chunks, self.fact_index.sections) if discover else None
        self.sparse = None
        if self.query_expansion == VI_SPARSE:
            from .sparse_api import SparseAPI
            self.sparse = SparseAPI(self.discovery, chunks)
        if self.query_expansion in (VI_FUSION, VI_RERANK, VI_CROSS):
            self.fusion_leads = {}
            for i in self.discovery.intros:
                self.fusion_leads.setdefault(chunks[i]["url"], i)
        self.semantic_api = SemanticAPI(root, chunks, self.fact_index.sections) if use_e5 else None
        self.hybrid_v2 = self.query_expansion == VI_HYBRID_V2 or self.fact_index is not None
        hybrid = self.query_expansion == VI_HYBRID or self.hybrid_v2
        if not self.with_context and not hybrid and self.query_expansion not in (None, VI_TECHNICAL_TERMS, VI_API_HINTS):
            raise DataError("Kiểu bổ sung thuật ngữ truy xuất không hợp lệ")
        self.keyword_index = KeywordIndex(chunks) if self.with_context or hybrid else None
        self.api_sections = {}
        if self.ranking != "cosine":
            self.api_sections = section_index if section_index is not None else api_sections(chunks, symbol_sections)
        self.symbol_focus = {}
        for symbol, indices in (symbol_focus or {}).items():
            parts = symbol.split(".")
            for start in range(len(parts)):
                alias = ".".join(parts[start:])
                if alias in self.api_sections and self.api_sections[alias] is self.api_sections.get(symbol):
                    self.symbol_focus.setdefault(alias, set()).update(indices)
        self.continuations = {}
        self.preceding = {}
        self.parent_sizes = Counter()
        self.definitions = {}
        self.definition_leads = {}
        if self.query_expansion in (VI_DEFINITION_COMPARE, VI_TYPED_COMPARE) and self.ranking == "api_anchor_context":
            for i, c in enumerate(chunks):
                if (c.get("parent_start") == 0 and c["evidence_role"] == "ordinary"
                        and not c.get("atomic_version_note") and QUALIFIED_NAME.fullmatch(urlsplit(c["url"]).fragment)):
                    body = chunk_body(c).partition("\n\n")[2]
                    if body.strip():
                        self.definitions[i] = " " + " ".join(re.findall(r"\w+", body.casefold())) + " "
                        if self.query_expansion == VI_TYPED_COMPARE:
                            lead = body.split(".", 1)[0]
                            self.definition_leads[i] = " ".join(re.findall(r"\w+", lead.casefold()))
        if self.ranking == "api_anchor_context":
            offsets = {(c["url"], c["parent_id"], c["parent_start"]): i for i, c in enumerate(chunks)
                       if c["evidence_role"] == "ordinary" and c.get("parent_start") is not None}
            for i, c in enumerate(chunks):
                if self.with_context and c.get("parent_start") is not None and not c.get("atomic_version_note"):
                    self.parent_sizes[c.get("parent_id")] += 1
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
    def load(cls, root, embedder, config, *, get_document_index=None):
        root = Path(root)
        index = load_document_index(root) if get_document_index is None else get_document_index()
        meta = index.meta
        path = "data/corpus/index/vectors.npy"
        if file_hash(root / path) != meta["vectors_sha256"]:
            raise DataError("Dữ liệu/chỉ mục đã đổi: " + path)
        if meta["embedding"] != embedder.identity:
            raise DataError("Mô hình hoặc tokenizer khác lúc lập chỉ mục")
        return cls(index.chunks, np.load(root / path, allow_pickle=False), embedder, meta, config,
                   symbol_map_version=index.symbol_map_version, symbol_focus=index.symbol_focus,
                   section_index=index.api_sections, root=root)

    def search(self, question, versions, mode, *, diagnostics=None):
        explicit_names = QUERY_SYMBOL.findall(question)
        if self.ranking == "api_anchor_context" and explicit_names:
            bindings = {}
            for variable, owner in re.findall(r"\b([A-Za-z_]\w*)\s*=\s*([A-Za-z_]\w*(?:\.[A-Za-z_]\w*)+)\s*\(", question):
                if owner in self.api_sections and len(re.findall(rf"\b{re.escape(variable)}\s*=(?!=)", question)) == 1:
                    bindings[variable] = owner
            for index, name in enumerate(explicit_names):
                variable, _, member = name.partition(".")
                qualified = f"{bindings[variable]}.{member}" if variable in bindings and member else name
                if qualified in self.api_sections:
                    explicit_names[index] = qualified
        names = explicit_names
        if not names and self.ranking == "api_anchor_context":
            # Unique short names are indexed by api_sections. Qualified names
            # and explicit calls take precedence over words such as parameters.
            assigned = set(re.findall(r"\b([A-Za-z_]\w*)\s*=(?!=)", question))
            names = [name for name in BARE_SYMBOL.findall(question) if name not in assigned]
        names = dict.fromkeys(names)
        matching_names = [name for name in names if name in self.api_sections]
        if self.config.get("pilot_312"):
            # Do not substitute another API or version when the pilot lacks a requested definition.
            for name in explicit_names:
                if "." not in name:
                    continue
                group = self.api_sections.get(name, ())
                if any(not any(self.version_masks[v][i] for i in group) for v in versions):
                    return []
        concepts = ()
        fact_parts, module = [], None
        if self.hybrid_v2 and self.ranking == "api_anchor_context" and not explicit_names:
            concepts = vietnamese_concepts(question)
            if self.fact_index and re.search(r"[?;]|\.\s", question.rstrip(" ?")):
                fact_parts = question_parts(question, (), descriptive=True)
                module = self.fact_index.module(question)
            # Literals and type names in a description are often operands.
            if concepts or (module and fact_parts):
                matching_names = [n for n in matching_names if n not in {"True", "False", "None", "bytes", "str", "token"}
                                  and not re.search(rf"\btrong\s+{re.escape(n)}\s*,", question, re.I)]
        clauses = (comparison_clauses(question) if self.compare_sections and self.ranking == "api_anchor_context"
                   and not explicit_names else [])
        pair = comparison_api_pair(clauses) if self.query_expansion == VI_TYPED_COMPARE else []
        conditions = {}
        if pair:
            related = {component for name in pair for component in name.split(".")}
            if "bytes.decode" in pair:
                related.add("byte")
            if set(matching_names) <= related and all(name in self.api_sections for name in pair):
                matching_names = []
            else:
                pair = []
        elif (self.query_expansion == VI_TYPED_COMPARE and self.ranking == "api_anchor_context"
              and not explicit_names):
            facets = section_facets(question)
            # "min" in the loanword "min-heap" describes the heap, not builtins.min.
            heap_label = ("heapq.heappushpop" in facets and "min-heap" in question.casefold()
                          and set(matching_names) <= {"min", "heap"})
            ascii_label = "json.dumps" in facets and set(matching_names) == {"ASCII"}
            if facets and (not matching_names or heap_label or ascii_label) and all(name in self.api_sections for name in facets):
                matching_names = list(facets)
                conditions = facets
            elif not matching_names:
                inferred = described_section(question)
                if inferred in self.api_sections:
                    matching_names = [inferred]
                    conditions = {inferred: behavior_phrases(question)}
        elif ((self.query_expansion == VI_API_HINTS or self.hybrid_v2) and self.ranking == "api_anchor_context" and not explicit_names
              and set(matching_names) <= {"str", "bytes", "bytearray"}):
            facets = affix_source_facets(question)
            if facets and all(name in self.api_sections for name in facets):
                matching_names = list(facets)
                conditions = facets
        if self.query_expansion not in (None, VI_TECHNICAL_TERMS) and self.ranking == "api_anchor_context" and not pair:
            for name, phrases in answer_source_facets(question).items():
                if name in matching_names:
                    conditions[name] = phrases
                elif name in self.api_sections and not (explicit_names or matching_names):
                    matching_names = [name]
                    conditions[name] = phrases
            if {"collections.Counter", "collections.Counter.subtract"} <= set(matching_names):
                conditions["collections.Counter"] = ("count of a missing element is zero",)
        matching_sections = [self.api_sections[name] for name in matching_names]
        primary = primary_scope_api(question, matching_names) if self.ranking == "api_anchor_context" else None
        parts = question_parts(question, matching_names) if (
            self.ranking == "api_anchor_context" and matching_sections) else []
        supplement, hints = None, ()
        original_supplement = None
        keywords = ()
        if self.query_expansion and self.ranking == "api_anchor_context" and not explicit_names and not matching_sections:
            supplement, hints = expand_vietnamese_query(question, api_hints=self.query_expansion != VI_TECHNICAL_TERMS)
            if self.keyword_index is not None and not hints:
                if self.hybrid_v2:
                    original_supplement = supplement
                    keywords = concepts
                else:
                    keywords = english_keyword_terms(question)
                if keywords:
                    supplement = " ".join(keywords)
        compare = len(clauses) == 2 and not matching_sections
        descriptive = (self.with_context and self.ranking == "api_anchor_context"
                       and not matching_sections and not explicit_names and (compare or not hints))
        if descriptive:
            parts = clauses if compare else question_parts(question, (), descriptive=True)
        discovery = ()
        api_scores = None
        can_discover = (self.discovery is not None and self.ranking == "api_anchor_context" and not explicit_names
                        and not matching_sections and not hints and not self.fact_index.module(question))
        if can_discover:
            discovery = discovery_terms(question)
            if self.query_expansion == VI_E5:
                api_scores = self.semantic_api.scores(question)
            if discovery and not supplement:
                supplement = " ".join(discovery)
        facts = []
        if fact_parts and not matching_sections and (module or not hints):
            facts = [fact_terms(part) for part in fact_parts]
            if not any(facts):
                facts = []
            else:
                parts = [" ".join(terms) or part for part, terms in zip(fact_parts, facts)]
        clause_hints = [(name,) for name in pair] if pair else [clause_api_hints(p) for p in clauses]
        clause_sections = [[i for name in hints_for_part for i in self.api_sections.get(name, ())
                            if self.chunks[i]["evidence_role"] == "ordinary" and not self.chunks[i].get("atomic_version_note")]
                           for hints_for_part in clause_hints] if compare else []
        part_terms = [english_keyword_terms(part) for part in parts] if descriptive else []
        definition_scores = []
        if compare and self.definitions:
            for part in parts:
                terms = definition_terms(part)
                weights = Counter()
                for term in terms:
                    needle = " " + term.casefold() + " "
                    hits = [i for i, body in self.definitions.items() if needle in body]
                    weight = np.log1p(len(self.definitions) / max(1, len(hits)))
                    for i in hits:
                        weights[i] += weight
                if self.definition_leads:
                    phrase, owner = operation_cues(part, question)
                    if phrase:
                        # Prefer the stated operation in the definition's first sentence.
                        # Weight it above incidental mentions in the rest of the passage.
                        bonus = max(weights.values(), default=0) + 1
                        for i, lead in self.definition_leads.items():
                            if " " + phrase + " " not in " " + lead + " ":
                                continue
                            family = urlsplit(self.chunks[i]["url"]).fragment.split(".", 1)[0]
                            exact = lead.removeprefix("return the ").startswith(phrase + " ")
                            weights[i] += bonus * (1 + int(family == owner) + int(exact))
                definition_scores.append(weights)
        hinted_indices = {i for name in hints for i in self.api_sections.get(name, ())
                          if self.chunks[i]["evidence_role"] == "ordinary"
                          and not self.chunks[i].get("atomic_version_note")}
        vector_question = question
        if self.accents and not explicit_names:
            if self.query_expansion in (VI_ACCENTS_HYBRID, VI_BEHAVIOR, VI_DETAIL, VI_SPARSE):
                restored = restore_hybrid(question, self.accents, self.fact_index.modules, diagnostics)
            else:
                restored = self.accents.restore(question, self.fact_index.modules)
            if restored != question and self.embedder.token_count(restored) <= self.embedder.max_seq_length:
                vector_question = restored
                if diagnostics is not None:
                    diagnostics["restored_query"] = restored
        queries = [vector_question, *parts]
        if original_supplement and original_supplement != supplement:
            queries.append(original_supplement)
        if supplement:
            queries.append(supplement)
        query_vectors = np.asarray(self.embedder.encode(queries))
        if (query_vectors.shape != (len(queries), self.vectors.shape[1])
                or not np.all(np.isfinite(query_vectors))
                or not np.allclose(np.linalg.norm(query_vectors, axis=1), 1, atol=1e-4)):
            raise DataError("Vector câu hỏi sai số chiều hoặc không chuẩn hóa")
        scores = self.vectors @ query_vectors.T
        similarity_scores = scores[:, 0]
        if supplement:
            similarity_scores = (similarity_scores + scores[:, -1]) / 2
        original_scores = scores[:, 0]
        if original_supplement:
            original_scores = (similarity_scores if original_supplement == supplement
                               else (original_scores + scores[:, -2]) / 2)

        extra_by_version = []

        fallback_scores = None

        def initial_rank(indices, top_k, mask=None, version=None):
            def allowed(i):
                return mask is None or mask[i]

            def fallback(base, lexical=(), original=()):
                nonlocal fallback_scores
                if not can_discover or self.query_expansion != VI_E5_FALLBACK:
                    return base
                # Agreement on an API matters even when the two passages differ.
                urls = {self.chunks[i]["url"] for i in lexical[:2]}
                if any(self.chunks[i]["url"] in urls for i in original):
                    return base
                if fallback_scores is None:
                    fallback_scores = self.semantic_api.scores(question)
                if diagnostics is not None:
                    diagnostics.setdefault("e5_passes", []).append(version or "all")
                lead = self.semantic_api.candidates(fallback_scores, allowed, limit=1)
                return list(dict.fromkeys(base[:top_k - 1] + lead + base))[:top_k]

            if not matching_sections:
                if descriptive:
                    def hybrid_order(column, terms):
                        semantic = _top_by_similarity(column, indices, CANDIDATE_COUNT)
                        lexical = self.keyword_index.search(terms, version) if terms else []
                        return reciprocal_rank_fusion(semantic, lexical, CANDIDATE_COUNT) if lexical else semantic

                    whole = hybrid_order(similarity_scores, keywords)
                    if not whole:
                        return []
                    rankings = [hybrid_order(scores[:, n], terms) for n, terms in enumerate(part_terms, 1)]
                    # Anchor the overall subject, then reserve a passage per clause. Break weak
                    # cross-language ties using agreement with the whole-question ranking.
                    seeds = []
                    for ranking in rankings:
                        seeds.append(reciprocal_rank_fusion(ranking, whole, 1)[0])
                    base = whole[:top_k]
                    if compare:
                        representatives = []
                        for n, (ranking, section) in enumerate(zip(rankings, clause_sections), 1):
                            best = max((i for i in section if allowed(i)), default=None,
                                       key=lambda i: (self.chunks[i].get("parent_start") == 0, scores[i, n], -i))
                            if best is None and definition_scores:
                                weights = definition_scores[n - 1]
                                # Bytes and text methods often have almost identical definitions.
                                text_subject = "chuỗi" in question.casefold() and "byte" not in question.casefold()
                                best = max((i for i in weights if allowed(i)), default=None,
                                           key=lambda i: (weights[i], text_subject and "#str." in self.chunks[i]["url"],
                                                          scores[i, n], -i))
                            if best is None:
                                best = next((i for i in ranking if self.chunks[i]["evidence_role"] == "ordinary"
                                             and not self.chunks[i].get("atomic_version_note")
                                             and QUALIFIED_NAME.fullmatch(urlsplit(self.chunks[i]["url"]).fragment)), None)
                            if best is not None:
                                representatives.append(best)
                        anchors = {urlsplit(self.chunks[i]["url"]).fragment for i in representatives}
                        if len(anchors) == 2:
                            base = list(dict.fromkeys(representatives + whole))[:top_k]
                    extra = [seed for seed in seeds if seed not in base]
                    completions = []
                    # Prefer completing a short source section over extending a long one
                    # where a single extra passage would still leave many gaps.
                    covered = Counter(self.chunks[i].get("parent_id") for i in set(base + seeds))
                    def gaps(seed):
                        parent = self.chunks[seed].get("parent_id")
                        return self.parent_sizes[parent] - covered[parent]

                    for seed in sorted(dict.fromkeys([*seeds, *base]), key=gaps):
                        for left, right in ((self.preceding.get(seed), seed), (seed, self.continuations.get(seed))):
                            if left is None or right is None:
                                continue
                            neighbor = left if right == seed else right
                            if allowed(neighbor) and adjacent_passages(self.chunks[left], self.chunks[right]):
                                if seed in base and gaps(seed) == 1:
                                    completions.append(neighbor)
                                else:
                                    extra.append(neighbor)
                    extra_by_version.append(list(dict.fromkeys(i for i in completions + extra if i not in base)))
                    return base
                discovered = self.discovery.candidates(discovery, similarity_scores, allowed) if discovery else []
                if api_scores is not None:
                    # Retain the first lexical match even when E5 disagrees.
                    leads = self.semantic_api.candidates(api_scores, allowed)
                    discovered = list(dict.fromkeys(discovered[:1] + leads + discovered))
                if facts:
                    semantic = _top_by_similarity(similarity_scores, indices, CANDIDATE_COUNT)
                    terms = tuple(dict.fromkeys(t for group in facts for t in group))
                    lexical = self.keyword_index.search(terms, version)
                    pool = reciprocal_rank_fusion(semantic, lexical, 2 * CANDIDATE_COUNT)
                    preferred = self.fact_index.rerank(self.chunks, pool + discovered, module, facts, scores, allowed)
                    # Keep the original hybrid ranking as the fallback. If the
                    # section already leads and some clauses lack translations,
                    # avoid displacing its supporting passages on weak evidence.
                    fallback = pool
                    if not module and keywords:
                        fallback = reciprocal_rank_fusion(
                            semantic, self.keyword_index.search(keywords, version), top_k)
                        if (preferred and fallback and not all(facts)
                                and self.chunks[preferred[0]]["url"] == self.chunks[fallback[0]]["url"]):
                            preferred = []
                    base = list(dict.fromkeys(preferred + fallback))[:top_k]
                    original = _top_by_similarity(original_scores, indices, top_k)
                    base, extra = _hybrid_context(self.chunks, base, original, allowed)
                    extra_by_version.append(extra)
                    return base
                if discovered:
                    semantic = _top_by_similarity(similarity_scores, indices, CANDIDATE_COUNT)
                    lexical = self.keyword_index.search(keywords or discovery, version)
                    pool = reciprocal_rank_fusion(semantic, lexical, top_k)
                    slots = 3 if api_scores is not None else 2
                    base = list(dict.fromkeys(discovered[:slots] + pool + discovered))[:top_k]
                    original = _top_by_similarity(original_scores, indices, top_k)
                    base, extra = _hybrid_context(self.chunks, base, original, allowed)
                    extra_by_version.append(extra)
                    return fallback(base, discovered, original)
                if keywords and (lexical := self.keyword_index.search(keywords, version)):
                    semantic = _top_by_similarity(similarity_scores, indices, CANDIDATE_COUNT)
                    base = reciprocal_rank_fusion(semantic, lexical, top_k)
                    if self.hybrid_v2:
                        original = _top_by_similarity(original_scores, indices, top_k)
                        base, extra = _hybrid_context(self.chunks, base, original, allowed)
                        extra_by_version.append(extra)
                        return fallback(base, lexical, original)
                    return base
                semantic = _top_by_similarity(similarity_scores, indices, top_k)
                hinted = max((i for i in hinted_indices if allowed(i)),
                             key=lambda i: (float(similarity_scores[i]), -i), default=None)
                if hinted is None:
                    return fallback(semantic)
                # Reserve one slot per ranking pass, even if several API hints match.
                return [hinted, *(i for i in semantic if i != hinted)][:top_k]

            def fill(preferred):
                preferred = list(dict.fromkeys(preferred))
                if len(preferred) < top_k:
                    preferred.extend(_top_by_similarity(similarity_scores, indices, top_k))
                    preferred = list(dict.fromkeys(preferred))
                return preferred[:top_k]

            # Rank the eligible passages for each named API independently.
            per_api = [sorted((i for i in section if allowed(i)), key=lambda i: (-float(similarity_scores[i]), i))
                       for section in matching_sections]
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
            direct_matches, continuations = [], []
            for name, section in zip(matching_names, per_api):
                if not conditions.get(name):
                    continue
                ordinary = [i for i in section if self.chunks[i]["evidence_role"] == "ordinary"
                            and not self.chunks[i].get("atomic_version_note")]
                for phrase in conditions[name]:
                    match = next((i for i in ordinary if phrase in " ".join(chunk_body(self.chunks[i]).lower().split())), None)
                    if match is not None:
                        direct_matches.append(match)
                        following = self.continuations.get(match)
                        if following in ordinary and adjacent_passages(self.chunks[match], self.chunks[following]):
                            continuations.append(following)
            definition_order.extend(direct_matches + continuations)
            # Mapped definitions need their subject/description (or the table's
            # applicability proof), even when signatures and examples score lower.
            focused = [[i for i in sorted(self.symbol_focus.get(name, set())) if allowed(i)]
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
                                     if i is not None and allowed(i))
                preferred.extend(section[rank] for rank in range(max(map(len, per_api), default=0))
                                 for section in per_api if rank < len(section))
                return fill(preferred)
            preferred = history_order + lifecycle_order + definition_order + focus_order
            preferred.extend(section[rank] for rank in range(2) for section in per_api if rank < len(section))
            for section in per_api:
                if section:
                    for neighbor in (self.preceding.get(section[0]), self.continuations.get(section[0])):
                        if neighbor is not None and allowed(neighbor):
                            preferred.append(neighbor)
            if self.ranking == "api_anchor_context":
                # Fill the remaining slots from the named APIs before unrelated
                # sections. Interleave APIs so the first one cannot take all slots.
                remaining = [section[rank] for rank in range(2, max(map(len, per_api), default=0))
                             for section in per_api if rank < len(section)]
                preferred.extend(remaining)
            return fill(preferred)

        def coverage_rank(indices, top_k, mask=None, version=None):
            base = initial_rank(indices, top_k, mask, version)
            if (self.query_expansion not in (VI_COVERAGE, VI_CONTIGUOUS, VI_ACCENTS, VI_ACCENTS_HYBRID, VI_BEHAVIOR, VI_DETAIL, VI_SPARSE, VI_FUSION, VI_RERANK, VI_CROSS, VI_TRANSLATE) or self.ranking != "api_anchor_context"
                    or explicit_names or matching_sections or hints):
                return base
            terms = discovery or discovery_terms(question)
            if not terms:
                return base
            scope = self.fact_index.module(question)
            def allowed(i):
                return (mask is None or mask[i]) and (not scope or self.chunks[i]["module"] == scope)
            pool = self.discovery.candidates(terms, similarity_scores, allowed, limit=64)
            preferred = self.discovery.coverage(terms, pool, behavior=self.query_expansion in (VI_BEHAVIOR, VI_DETAIL, VI_SPARSE))
            if diagnostics is not None:
                diagnostics.setdefault("api_candidates", []).append({
                    "version": version, "initial": [self.chunks[i]["chunk_id"] for i in base],
                    "pool": [self.chunks[i]["chunk_id"] for i in pool],
                    "preferred": [self.chunks[i]["chunk_id"] for i in preferred[:2]]})
            if not preferred or preferred[0] in base:
                return base
            # Reserve both preferred slots, even if a preferred lead was last.
            # Keep displaced passages available if the token budget permits.
            result = list(dict.fromkeys(base[:top_k - len(preferred[:2])] + preferred[:2] + base))
            if len(result) > top_k:
                extra_by_version.append(result[top_k:])
            return result[:top_k]

        translated_terms = ()
        if self.translator and can_discover and translatable(question):
            english = self.translator.translate(question)
            if english and self.embedder.token_count(english) <= self.embedder.max_seq_length:
                translated_terms = english_terms(english)
                if len(translated_terms) >= 2:
                    translated_scores = self.vectors @ self.embedder.encode([english])[0]
                    if diagnostics is not None:
                        diagnostics["translation"] = english

        fusion = None
        offers = []
        fusion_scores = None
        if self.query_expansion in (VI_FUSION, VI_RERANK, VI_CROSS) and can_discover:
            fusion = APICandidates(self, self.semantic_api)
            if translatable(question):
                fusion_scores = self.semantic_api.scores(question)

        def ranked(indices, top_k, mask=None, version=None):
            base = coverage_rank(indices, top_k, mask, version)
            if self.sparse and can_discover and len(versions) == 1:
                pool = self.sparse.rank(question, discovery, similarity_scores,
                                        lambda i: mask is None or mask[i])
                if diagnostics is not None:
                    diagnostics["sparse_ids"] = [self.chunks[i]["chunk_id"] for i in pool]
                if pool and pool[0] not in base:
                    merged = list(dict.fromkeys(base[:3] + pool[:1] + base))
                    extra_by_version.insert(0, merged[top_k:])
                    return merged[:top_k]
            if fusion is not None:
                if self.query_expansion in (VI_RERANK, VI_CROSS):
                    urls = fusion.proposals(question, version, scores[:, 0], fusion_scores, 5)
                    leads = [self.fusion_leads[url] for url in urls]
                    offers.append((version, [i for i in leads if mask is None or mask[i]]))
                    if diagnostics is not None:
                        diagnostics.setdefault("fusion_urls", []).append(urls)
                    return base
                base, extra, urls = fusion.select(question, version, scores[:, 0], fusion_scores, base, top_k)
                if extra:
                    extra_by_version.append(extra)
                if diagnostics is not None:
                    diagnostics.setdefault("fusion_urls", []).append(urls)
                return base
            if len(translated_terms) < 2:
                return base
            def allowed(i):
                return mask is None or mask[i]
            pool = self.discovery.candidates(translated_terms, translated_scores, allowed, limit=64)
            preferred = self.discovery.coverage(translated_terms, pool)
            if diagnostics is not None:
                diagnostics.setdefault("translation_leads", []).append(
                    [self.chunks[i]["chunk_id"] for i in preferred[:2]])
            if not preferred or preferred[0] in base:
                return base
            # Keep the original top-k intact. Only use spare context for translation.
            extra_by_version.insert(0, preferred[:1])
            return base

        if mode == "A":
            selected_indices = ranked(self.all_indices, 5 * len(versions))
        elif mode in ("B", "C"):
            ranked_by_version = [
                ranked(self.version_indices[version], 5, self.version_masks[version], version)
                for version in versions if version in self.version_indices
            ]
            # Round-robin gives both versions a fair chance under the shared budget.
            selected_indices = []
            for rank in range(5):
                for version_indices in ranked_by_version:
                    if rank < len(version_indices) and version_indices[rank] not in selected_indices:
                        selected_indices.append(version_indices[rank])
        else:
            raise DataError("Chế độ truy xuất không hợp lệ")
        # Admit original hits first under the existing token limit. Interleave extra
        # passages across versions just as for the original comparison ranking.
        neighbors = []
        details = {}
        if self.neighbors and self.ranking == "api_anchor_context":
            terms = tuple(dict.fromkeys((*fact_terms(question), *discovery_terms(question))))
            api_seeds = [i for i in selected_indices
                         if QUALIFIED_NAME.fullmatch(urlsplit(self.chunks[i]["url"]).fragment)]
            neighbors = self.neighbors.candidates(api_seeds, terms)
            neighbors = [i for i in neighbors if mode == "A" or any(
                self.version_masks[v][i] for v in versions if v in self.version_masks)]
            if self.query_expansion in (VI_DETAIL, VI_SPARSE):
                details = self.neighbors.detail_links(api_seeds, terms)
                neighbors = [i for i in neighbors if i not in details]
                selected_indices = self.neighbors.order_details(
                    selected_indices, details, single_version=len(versions) == 1)
                if diagnostics is not None:
                    diagnostics["detail_ids"] = [self.chunks[i]["chunk_id"] for i in details]
            selected_indices.extend(neighbors)
            if diagnostics is not None:
                diagnostics["adjacent_ids"] = [self.chunks[i]["chunk_id"] for i in neighbors]
        seen = set(selected_indices)
        for rank in range(max(map(len, extra_by_version), default=0)):
            for extra in extra_by_version:
                if rank < len(extra) and extra[rank] not in seen:
                    selected_indices.append(extra[rank])
                    seen.add(extra[rank])
        context_token_limit = self.config["context_tokens_single" if len(versions) == 1 else "context_tokens_compare"]
        if diagnostics is not None:
            diagnostics["pre_context_ids"] = [self.chunks[i]["chunk_id"] for i in selected_indices]
            diagnostics["context_limit"] = context_token_limit
            diagnostics["context_skips"] = []
        evidence = []
        prompt_evidence = []
        admitted = set()
        for chunk_index in selected_indices:
            if chunk_index in details and details[chunk_index] not in admitted:
                if diagnostics is not None:
                    diagnostics["context_skips"].append({
                        "id": self.chunks[chunk_index]["chunk_id"], "reason": "missing_seed"})
                continue
            if (chunk_index in neighbors
                    and self.neighbors.left.get(chunk_index) not in admitted
                    and self.neighbors.right.get(chunk_index) not in admitted):
                if diagnostics is not None:
                    diagnostics["context_skips"].append({
                        "id": self.chunks[chunk_index]["chunk_id"], "reason": "missing_neighbor"})
                continue
            item = dict(self.chunks[chunk_index], score=float(similarity_scores[chunk_index]))
            # Budget counts all serialized evidence (incl. metadata), using the same
            # embedding tokenizer for A/B. It is NOT the provider's billing tokenizer.
            prompt_item = evidence_for_prompt([item])[0]
            serialized = json.dumps(prompt_evidence + [prompt_item], ensure_ascii=False)
            trial_tokens = self.embedder.token_count(serialized)
            if trial_tokens <= context_token_limit:
                evidence.append(item)
                admitted.add(chunk_index)
                prompt_evidence.append(prompt_item)
            elif diagnostics is not None:
                diagnostics["context_skips"].append({
                    "id": item["chunk_id"], "reason": "budget", "trial_tokens": trial_tokens})
        for version, leads in offers:
            candidates = [dict(self.chunks[i], score=float(similarity_scores[i])) for i in leads]
            pair_score = (lambda items: self.cross_encoder.score(question, items)) if self.cross_encoder else None
            evidence = rerank(evidence, candidates, terms, version, context_token_limit,
                              self.embedder.token_count, diagnostics, pair_score=pair_score)
        return evidence


def lookup_sources(question, versions, mode, get_retriever, *, get_document_index=None, pilot=False):
    request = prepare(question, versions, mode, pilot=pilot)
    result = {**request, "question": question, "evidence": []}
    if request["status"] != "ready":
        return result
    if mode == "B" and get_document_index is not None and (symbol := exact_api_name(question)):
        matches = exact_api_passages(get_document_index(), symbol, request["versions"])
        if matches is not None:
            result.update(symbol=symbol, missing_versions=[v for v, rows in matches.items() if not rows],
                          evidence=[chunk for rows in matches.values() for chunk in rows])
            return result
    result["evidence"] = get_retriever().search(question, request["versions"], mode)
    return result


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
                          "corpus_version": meta["corpus_version"], "metadata": "data/corpus/index/meta.json"}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
