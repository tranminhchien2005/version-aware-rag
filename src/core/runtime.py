"""Lazy construction: clarification requests do not load models or require a key."""
from .common import ROOT, DataError, load_config, load_environment
from ..retrieval.document_index import CHUNKS_PATH, META_PATH
from ..generation.llm_client import GeminiClient
from .pipeline import Pipeline

INDEX_FILES = (CHUNKS_PATH, "data/corpus/index/vectors.npy", META_PATH)


def index_files(root):
    paths = tuple(root / name for name in INDEX_FILES)
    if any(not path.is_file() for path in paths):
        raise DataError("Chưa có corpus/chỉ mục. Chạy src.retrieval.collect, src.retrieval.chunk và src.retrieval.retrieve theo README trước.")
    return paths


def make_retriever(config, root=ROOT, *, allow_model_download=False, get_document_index=None):
    index_files(root)
    from ..retrieval.embedding import SentenceEmbedder
    from ..retrieval.retrieve import Retriever
    return Retriever.load(root, SentenceEmbedder(config, allow_download=allow_model_download), config,
                          get_document_index=get_document_index)


def make_pipeline(root=ROOT, retriever_factory=None, log_path=None, interaction_id=None, *, save_history=True,
                  config=None):
    load_environment(root)
    config = load_config(root) if config is None else dict(config)
    history_path = (log_path or root / ".local/application.jsonl") if save_history else None
    return Pipeline(retriever_factory or (lambda: make_retriever(config, root)), lambda: GeminiClient(config), config,
                    log_path=history_path, interaction_id=interaction_id)
