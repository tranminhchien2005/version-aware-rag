"""Restore accents for the retrieval vector only, never rewrite the user input."""
import re
import unicodedata
from pathlib import Path

from ..core.common import DataError, file_hash
from .query_terms import _fold_vietnamese

MODEL = "hao0256/vit5-vietnamese-diacritics"
REVISION = "6eb5cfe2c63fab3561c15673c6f2279d4da82e50"
CACHE = Path.home() / ".cache/huggingface/hub"
_CUES = re.compile(r"\b(?:ham|nao|minh|muon|dung|lay|lam|sao|cach|gi|kiem|tra|tinh|can|duoc|khong|cho|trong|bao|nhieu|mot|nhan|nhu|the|de|tao|biet)\b", re.I)
_CODE = re.compile(r"""[\x60"'/\\=<>_{}\[\]@]|://|\w+\.\w+|\w+\s*\(""")
_KEEP = set("python file list set dict tuple int float str string bytes byte bool true false none "
            "class type path shell module code input output read write import return print default "
            "data text mode in is or and not for if else from to as on of with".split())


def eligible(text):
    return (text.isascii() and not _CODE.search(text) and len(text) <= 512
            and len(set(_CUES.findall(text.lower()))) >= 2)


def apply_accents(text, prediction, protected=(), *, technical_positions=()):
    """Accept only one-to-one words and copy all original separators and casing."""
    words = list(re.finditer(r"\w+", text))
    predicted = re.findall(r"\w+", unicodedata.normalize("NFC", prediction.lower()))
    if len(words) != len(predicted):
        return text
    parts = []
    offset = 0
    for index, (match, new) in enumerate(zip(words, predicted)):
        old = match[0]
        if _fold_vietnamese(new) != old.lower():
            return text
        if (not old.isalpha() or old.isupper() or not (old.islower() or old.istitle())
                or (old.lower() in _KEEP and index not in technical_positions) or old.lower() in protected):
            new = old
        elif old.istitle():
            new = new.capitalize()
        parts.extend((text[offset:match.start()], new))
        offset = match.end()
    return "".join(parts) + text[offset:]


class AccentRestorer:
    def __init__(self):
        from transformers import AutoModelForSeq2SeqLM, PreTrainedTokenizerFast
        path = CACHE / ("models--" + MODEL.replace("/", "--")) / "snapshots" / REVISION
        if not (path / "model.safetensors").is_file():
            raise DataError("Thiếu ViT5. Chạy python -m src.retrieval.vi_accents để tải.")
        self.tokenizer = PreTrainedTokenizerFast.from_pretrained(path, local_files_only=True)
        self.model = AutoModelForSeq2SeqLM.from_pretrained(
            path, local_files_only=True, trust_remote_code=False, use_safetensors=True).eval()
        self.identity = dict(name=MODEL, revision=REVISION, weights_sha256=file_hash(path / "model.safetensors"),
                             tokenizer_sha256=file_hash(path / "tokenizer.json"))

    def restore(self, text, protected=()):
        if not eligible(text):
            return text
        import torch
        inputs = self.tokenizer(text.lower(), return_tensors="pt", return_token_type_ids=False)
        if inputs.input_ids.shape[1] > 192:
            return text
        with torch.inference_mode():
            ids = self.model.generate(**inputs, max_length=192, do_sample=False, num_beams=1)[0]
        return apply_accents(text, self.tokenizer.decode(ids, skip_special_tokens=True), protected)


if __name__ == "__main__":
    from huggingface_hub import snapshot_download
    snapshot_download(MODEL, revision=REVISION, cache_dir=CACHE,
                      allow_patterns=["*.json", "model.safetensors"], ignore_patterns=["*/*"])
