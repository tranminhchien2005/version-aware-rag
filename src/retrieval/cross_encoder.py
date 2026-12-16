"""Optional local pair scoring. No download during retrieval."""
from pathlib import Path

from ..core.common import DataError, file_hash

MODEL = "cross-encoder/mmarco-mMiniLMv2-L12-H384-v1"
REVISION = "1427fd652930e4ba29e8149678df786c240d8825"
CACHE = Path.home() / ".cache/huggingface/hub"


class LocalCrossEncoder:
    def __init__(self):
        from transformers import AutoModelForSequenceClassification, AutoTokenizer
        path = CACHE / ("models--" + MODEL.replace("/", "--")) / "snapshots" / REVISION
        if not (path / "model.safetensors").is_file():
            raise DataError("Thiếu Cross-Encoder. Chạy python -m src.retrieval.cross_encoder để tải.")
        self.tokenizer = AutoTokenizer.from_pretrained(path, local_files_only=True, trust_remote_code=False)
        self.model = AutoModelForSequenceClassification.from_pretrained(
            path, local_files_only=True, trust_remote_code=False, use_safetensors=True).eval()
        self.identity = dict(name=MODEL, revision=REVISION, weights_sha256=file_hash(path / "model.safetensors"),
                             tokenizer_sha256=file_hash(path / "tokenizer.json"))

    def score(self, question, items):
        import torch
        if not items:
            return {}
        texts = [item["url"].partition("#")[2] + "\n" + item["text"] for item in items]
        batch = self.tokenizer([question] * len(items), texts, padding=True, truncation=False, return_tensors="pt")
        if batch["input_ids"].shape[1] > 512:
            raise DataError("Cặp câu hỏi và đoạn nguồn vượt giới hạn 512 token của Cross-Encoder.")
        with torch.inference_mode():
            logits = self.model(**batch).logits
        if logits.shape != (len(items), 1) or not torch.isfinite(logits).all():
            raise DataError("Điểm Cross-Encoder không hợp lệ.")
        return {item["chunk_id"]: value for item, value in zip(items, logits[:, 0].tolist(), strict=True)}


if __name__ == "__main__":
    from huggingface_hub import snapshot_download
    snapshot_download(MODEL, revision=REVISION, cache_dir=CACHE,
                      allow_patterns=["*.json", "model.safetensors", "sentencepiece.bpe.model"],
                      ignore_patterns=["*/*"])
