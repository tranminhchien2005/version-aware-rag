"""Session-level search choices for the Python 3.10/3.11 interface."""
from ..retrieval.query_terms import QUERY_EXPANSION_CONFIG, VI_SPARSE

STANDARD = "Tiêu chuẩn"
ADVANCED = "Nâng cao (thử nghiệm)"
MODES = (STANDARD, ADVANCED)


def advanced_available():
    from ..retrieval.vi_accents import CACHE, MODEL, REVISION
    path = CACHE / ("models--" + MODEL.replace("/", "--")) / "snapshots" / REVISION
    return all((path / name).is_file() for name in ("model.safetensors", "tokenizer.json", "config.json"))


def search_config(config, mode):
    selected = dict(config)
    if mode == ADVANCED:
        selected[QUERY_EXPANSION_CONFIG] = VI_SPARSE
    return selected


def saved_mode(record):
    config = record.get("config")
    if isinstance(config, dict) and config.get(QUERY_EXPANSION_CONFIG) == VI_SPARSE:
        return ADVANCED
    return STANDARD
