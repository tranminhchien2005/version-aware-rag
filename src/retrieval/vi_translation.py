"""Optional local Vietnamese to English query translation."""
import re
import unicodedata

from ..core.common import DataError, ROOT


MODEL = "Helsinki-NLP/opus-mt-vi-en"
REVISION = "c8d2853e77f5fae31124d993e0b35176b1c8914e"
STOP = frozenset("""
the and for with from which what how who that this these those function method
use used using can could would should want need have does when will there
python please into are you your get make like without some about where
""".split())


def translatable(text):
    # A model trained on accented text can hallucinate names on ASCII input.
    return bool(re.search(r"[ăâđêôơưàáảãạèéẻẽẹìíỉĩịòóỏõọùúủũụỳýỷỹỵấ-ự]",
                          unicodedata.normalize("NFC", text).casefold()))


def english_terms(text):
    words = re.findall(r"[a-z]{3,}", text.lower())
    return tuple(dict.fromkeys(w for w in words if w not in STOP))[:16]


class LocalTranslator:
    def __init__(self):
        try:
            from transformers import MarianMTModel, MarianTokenizer
            path = ROOT / ".cache/huggingface/hub" / ("models--" + MODEL.replace("/", "--")) / "snapshots" / REVISION
            if not path.is_dir():
                raise DataError("Chưa có mô hình dịch. Chạy python -m src.retrieval.vi_translation để tải.")
            self.tokenizer = MarianTokenizer.from_pretrained(path, local_files_only=True)
            self.model = MarianMTModel.from_pretrained(path, local_files_only=True, weights_only=True).eval()
        except ImportError as exc:
            raise DataError("Chạy python -m pip install -r requirements.translation.txt để dùng chế độ dịch.") from exc

    def translate(self, text):
        inputs = self.tokenizer(unicodedata.normalize("NFC", text), return_tensors="pt")
        if inputs.input_ids.shape[1] > self.model.config.max_position_embeddings:
            return ""
        ids = self.model.generate(**inputs, max_length=96, num_beams=2)[0]
        if len(ids) >= 96:
            return ""
        return self.tokenizer.decode(ids, skip_special_tokens=True).strip()


if __name__ == "__main__":
    from huggingface_hub import snapshot_download
    snapshot_download(MODEL, revision=REVISION, cache_dir=ROOT / ".cache/huggingface/hub",
                      allow_patterns=["*.json", "*.spm", "pytorch_model.bin"])
