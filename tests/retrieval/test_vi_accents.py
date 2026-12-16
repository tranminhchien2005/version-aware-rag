import unicodedata
import unittest
from unittest.mock import patch

from src.retrieval.query_terms import VI_ACCENTS
from src.retrieval.vi_accents import AccentRestorer, apply_accents, eligible
from tests.fixtures import CONFIG, retriever
from tests.retrieval.test_fact_ranking import passage


class AccentTests(unittest.TestCase):
    def test_only_plain_unaccented_descriptions(self):
        self.assertTrue(eligible("Dung ham nao de tao tep?"))
        restorer = AccentRestorer.__new__(AccentRestorer)
        for text in ("Dùng hàm nào?", "How can I open a file?", "ham nao `foo`",
                     "ham nao os.path", "ham nao foo()", "ham nao foo_bar",
                     "ham nao a=1", 'ham nao "test"', "ham nao /tmp/a", "ham nao " * 100):
            self.assertEqual(restorer.restore(text), text)

    def test_preserve_case_spacing_technical_terms_and_numbers(self):
        text = "Dung  ham nao, trong re de lay bytes va JSON 123?"
        output = "dùng hàm nào trong rè để lấy bytés và jsón 123"
        expected = "Dùng  hàm nào, trong re để lấy bytes và JSON 123?"
        self.assertEqual(apply_accents(text, unicodedata.normalize("NFD", output), {"re"}), expected)

    def test_reject_changed_words_and_missing_or_extra_tokens(self):
        text = "Lam sao lay tep?"
        for prediction in ("làm sao lấy", "làm sao lấy tệp mới", "làm sao đọc tệp", "lấy tệp làm sao"):
            self.assertEqual(apply_accents(text, prediction), text)

    @patch("src.retrieval.retrieve.AccentRestorer")
    def test_restored_vector_only_and_explicit_api_bypass(self, factory):
        rt = retriever([passage("a", "sample.func", "Dummy.")],
                       config=dict(CONFIG, retrieval_ranking="api_anchor_context",
                                   retrieval_query_expansion=VI_ACCENTS))
        restorer = factory.return_value
        rt.search("sample.func() la gi?", ["3.11"], "B")
        restorer.restore.assert_not_called()
        restorer.restore.return_value = "Làm sao lấy tệp?"
        details = {}
        with patch.object(rt.embedder, "encode", wraps=rt.embedder.encode) as encode:
            rt.search("Lam sao lay tep?", ["3.11"], "B", diagnostics=details)
            self.assertEqual(encode.call_args.args[0][0], "Làm sao lấy tệp?")
            self.assertEqual(details["restored_query"], "Làm sao lấy tệp?")
            restorer.restore.return_value = "tệp " * 200
            rt.search("Lam sao lay tep?", ["3.11"], "B")
            self.assertEqual(encode.call_args.args[0][0], "Lam sao lay tep?")
