"""Optional multilingual index over API introductions, independent of P0 vectors."""
from pathlib import Path

import numpy as np

from ..core.common import ROOT, DataError, digest, file_hash
from .embedding import SentenceEmbedder


MODEL = {"embedding_model": "intfloat/multilingual-e5-small",
         "embedding_revision": "614241f622f53c4eeff9890bdc4f31cfecc418b3", "embedding_device": "cpu"}


def passages(chunks, sections):
    result = {}
    for ids in sections.values():
        ordered = sorted(ids, key=lambda i: (chunks[i].get("parent_start") or 0, i))
        lead = ordered[0]
        text = chunks[lead]["text"]
        if len(text.split()) < 12 and len(ordered) > 1:
            text += " " + chunks[ordered[1]]["text"]
        result[lead] = "passage: " + " ".join(text.split())
    return result


def cache_path(root, docs):
    key = digest([MODEL, list(docs.items())])
    return Path(root) / ".cache" / "semantic_api" / (key + ".npy")


def build(root, chunks, sections, encoder):
    docs = passages(chunks, sections)
    path = cache_path(root, docs)
    unique = list(dict.fromkeys(docs.values()))
    ordered = sorted(unique, key=len)
    vectors = {}
    for start in range(0, len(ordered), 64):
        batch = ordered[start:start + 64]
        vectors.update(zip(batch, encoder.encode(batch), strict=True))
        if start % 1024 == 0:
            print(start + len(batch), "/", len(ordered), flush=True)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    with tmp.open("wb") as f:
        np.save(f, np.asarray([vectors[t] for t in unique], dtype=np.float32), allow_pickle=False)
    tmp.replace(path)
    return path


class SemanticAPI:
    def __init__(self, root, chunks, sections):
        docs = passages(chunks, sections)
        path = cache_path(root, docs)
        if not path.exists():
            raise DataError("Thiếu chỉ mục E5. Chạy python -m src.retrieval.semantic_api trước.")
        slots = {text: i for i, text in enumerate(dict.fromkeys(docs.values()))}
        self.leads = list(docs)
        self.rows = np.array([slots[text] for text in docs.values()], dtype=np.intp)
        self.vectors = np.load(path, allow_pickle=False)
        if (self.vectors.ndim != 2 or len(self.vectors) != len(slots)
                or not np.allclose(np.linalg.norm(self.vectors, axis=1), 1, atol=1e-4)):
            raise DataError("Chỉ mục E5 sai kích thước hoặc chưa chuẩn hóa")
        self.encoder = SentenceEmbedder(MODEL)
        self.identity = dict(self.encoder.identity, vectors_sha256=file_hash(path))

    def scores(self, question):
        query = self.encoder.encode(["query: " + question])[0]
        if query.shape != (self.vectors.shape[1],) or not np.isclose(np.linalg.norm(query), 1, atol=1e-4):
            raise DataError("Vector truy vấn E5 không hợp lệ")
        return (self.vectors @ query)[self.rows]

    def candidates(self, scores, allowed, limit=2):
        eligible = ((float(score), i) for score, i in zip(scores, self.leads, strict=True) if allowed(i))
        return [i for _, i in sorted(eligible, key=lambda pair: (-pair[0], pair[1]))[:limit]]


if __name__ == "__main__":
    import argparse
    import torch
    from .document_index import load_document_index
    from .fact_ranking import FactIndex

    parser = argparse.ArgumentParser()
    parser.add_argument("--download", action="store_true")
    args = parser.parse_args()
    torch.set_num_threads(min(torch.get_num_threads(), 6))
    encoder = SentenceEmbedder(MODEL, allow_download=args.download)
    chunks = load_document_index(ROOT).chunks
    print(build(ROOT, chunks, FactIndex(chunks).sections, encoder))
