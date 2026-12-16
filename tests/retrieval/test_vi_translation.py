import unittest
import unicodedata
from unittest.mock import patch

from src.retrieval.query_terms import VI_COVERAGE, VI_TRANSLATE
from src.retrieval.vi_translation import english_terms, translatable
from tests.fixtures import CONFIG, retriever
from tests.retrieval.test_fact_ranking import passage


class TranslationTests(unittest.TestCase):
    def setUp(self):
        self.docs = [passage(str(i), f"sample.item_{i}", "Dummy.") for i in range(7)]
        self.docs += [passage(v, "sample.target", "Calculate harmonic mean.", v)
                      for v in ("3.10", "3.11")]
        self.config = dict(CONFIG, retrieval_ranking="api_anchor_context", retrieval_query_expansion=VI_TRANSLATE)

    def test_language_and_terms(self):
        self.assertFalse(translatable("Lam sao kiem tra?"))
        self.assertTrue(translatable(unicodedata.normalize("NFD", "Được chứ?")))
        self.assertEqual(english_terms("Which function can calculate harmonic mean? Mean!"),
                         ("calculate", "harmonic", "mean"))

    @patch("src.retrieval.retrieve.LocalTranslator")
    def test_translate_once_filter_each_version(self, translator):
        translator.return_value.translate.return_value = "Calculate harmonic mean"
        rt = retriever(self.docs, config=self.config)
        details = {}
        rows = rt.search("Làm sao vậy?", ["3.10", "3.11"], "B", diagnostics=details)
        translator.return_value.translate.assert_called_once()
        self.assertEqual(details["translation_leads"], [["3.10"], ["3.11"]])
        for version in ("3.10", "3.11"):
            ids = [r["chunk_id"] for r in rows if r["source_version"] == version]
            self.assertIn(version, ids)
            self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual([r["chunk_id"] for r in rows if r["source_version"] == "3.11"][:5], list("01234"))
        with patch.dict(self.config, context_tokens_single=1):
            self.assertEqual(rt.search("Làm sao vậy?", ["3.11"], "B"), [])

    @patch("src.retrieval.retrieve.LocalTranslator")
    def test_skips_and_invalid_output_keep_original_ranking(self, translator):
        rt = retriever(self.docs, config=self.config)
        base = retriever(self.docs, config=dict(self.config, retrieval_query_expansion=VI_COVERAGE))
        for q in ("Lam sao vay?", "sample.target() làm gì?", "Trong sample, làm sao vậy?"):
            self.assertEqual(rt.search(q, ["3.11"], "B"), base.search(q, ["3.11"], "B"))
        translator.return_value.translate.assert_not_called()
        for output in ("", "use", "harmonic mean " * 100):
            translator.return_value.translate.return_value = output
            q = "Làm sao vậy?"
            self.assertEqual(rt.search(q, ["3.11"], "B"), base.search(q, ["3.11"], "B"))
