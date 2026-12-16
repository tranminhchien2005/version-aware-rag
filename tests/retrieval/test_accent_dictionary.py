import unittest
from unittest.mock import Mock, patch

from src.retrieval.accent_dictionary import lexicon, restore_hybrid
from src.retrieval.query_terms import VI_ACCENTS_HYBRID, _fold_vietnamese
from tests.fixtures import CONFIG, retriever
from tests.retrieval.test_fact_ranking import passage


class AccentDictionaryTests(unittest.TestCase):
    def test_ambiguous_forms_are_omitted(self):
        self.assertEqual(lexicon(["tôi", "tới", "đường dẫn"]), {("duong", "dan"): ("đường", "dẫn")})

    def test_technical_phrase_without_model(self):
        model = Mock()
        trace = {}
        text = "Dung  ham nao de tinh can bac hai?"
        restored = restore_hybrid(text, model, diagnostics=trace)
        self.assertEqual(restored, "Dùng  hàm nào để tính căn bậc hai?")
        self.assertEqual(trace["accent_route"], "dictionary")
        model.restore.assert_not_called()

    def test_model_cannot_change_known_terms_or_identifiers(self):
        model = Mock()
        text = "Ham nao lay duong dan XYZ quyen truy xuat?"
        model.restore.return_value = "Hàm nào lấy dương đàn XYZ quyền truy xuất?"
        trace = {}
        result = restore_hybrid(text, model, diagnostics=trace)
        self.assertEqual(trace["accent_route"], "vit5")
        self.assertEqual(result, "Hàm nào lấy đường dẫn XYZ quyền truy xuất?")
        model.restore.return_value = "lỗi đổi nội dung"
        self.assertEqual(_fold_vietnamese(restore_hybrid(text, model)), text.lower())

    def test_skip_literals_existing_accents_and_english(self):
        model = Mock()
        for text in ('Dung ham nao "abc"?', "Ham nao os.path?", "Hàm nào?", "Where is the file?"):
            self.assertEqual(restore_hybrid(text, model), text)
        self.assertIn("trong re", restore_hybrid("Ham nao trong re?", model, {"re"}))
        model.restore.assert_not_called()

    def test_technical_to_does_not_change_other_english_tokens(self):
        model = Mock()
        model.restore.return_value = "dùng hàm nào tính to hợp từ file to file?"
        text = "Dung ham nao tinh to hop tu file to file?"
        self.assertEqual(restore_hybrid(text, model), "Dùng hàm nào tính tổ hợp từ file to file?")

    def test_contextual_single_words_survive_model_route(self):
        model = Mock()
        model.restore.return_value = "hàm nào xử lý một chuỗi đặc biệt và phân loại ký tự?"
        text = "Ham nao xu ly mot chuoi dac biet va phan loai ky tu?"
        self.assertIn("phân loại", restore_hybrid(text, model))
        model.restore.assert_called_once()

    @patch("src.retrieval.retrieve.AccentRestorer")
    def test_only_changes_vector_input(self, factory):
        config = dict(CONFIG, retrieval_ranking="api_anchor_context", retrieval_query_expansion=VI_ACCENTS_HYBRID)
        rt = retriever([passage("a", "sample.func", "Dummy.")], config=config)
        details = {}
        with patch.object(rt.embedder, "encode", wraps=rt.embedder.encode) as encode:
            rt.search("Ham nao tao tep?", ["3.11"], "B", diagnostics=details)
            self.assertEqual(encode.call_args.args[0][0], "Hàm nào tạo tệp?")
        self.assertEqual(details["accent_route"], "dictionary")
        factory.return_value.restore.assert_not_called()
