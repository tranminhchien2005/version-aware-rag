"""Lazy construction: clarification requests do not load models or require a key."""
from .common import ROOT, DataError, load_config, load_environment
from .llm_client import GeminiClient
from .pipeline import Pipeline


def index_files(root):
    paths = tuple(root / name for name in ("data/chunks.jsonl", "data/index/vectors.npy", "data/index/meta.json"))
    if any(not path.is_file() for path in paths):
        raise DataError("Chưa có corpus/chỉ mục. Chạy src.collect, src.chunk và src.retrieve theo README trước.")
    return paths


def make_retriever(config, root=ROOT):
    index_files(root)
    from .embedding import SentenceEmbedder
    from .retrieve import Retriever
    return Retriever.load(root, SentenceEmbedder(config), config)


def make_pipeline(root=ROOT, retriever_factory=None, log_path=None, interaction_id=None):
    load_environment(root)
    config = load_config(root)
    return Pipeline(retriever_factory or (lambda: make_retriever(config, root)), lambda: GeminiClient(config), config,
                    log_path=log_path or root / "results/runs/application.jsonl", interaction_id=interaction_id)
