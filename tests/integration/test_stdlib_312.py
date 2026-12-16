import unittest

from src.core.common import DataError, PILOT_ROOT, ROOT, STDLIB_ROOT, corpus_root
from src.retrieval.document_index import api_sections
from src.core.version_policy import validate_chunk
from tests.fixtures import chunk


class StdlibTests(unittest.TestCase):
    def test_separate_roots(self):
        self.assertEqual(corpus_root({}), ROOT)
        self.assertEqual(corpus_root(dict(pilot_312=True)), PILOT_ROOT)
        self.assertEqual(corpus_root(dict(pilot_312=True, stdlib_312=True)), STDLIB_ROOT)

    def test_extended_source(self):
        url = "https://docs.python.org/3.12/library/random.html#random.binomialvariate"
        item = dict(chunk("3.12", "3.12"), module="random", url=url)
        validate_chunk(item)
        for change in (dict(module="math"), dict(url=url.replace("library", "howto")),
                       dict(source_version="3.11"), dict(evidence_role="history_note")):
            with self.assertRaises(DataError):
                validate_chunk(dict(item, **change))

    def test_builtin_across_versions(self):
        rows = [dict(module=m, source_version=v, url=f"https://docs.python.org/{v}/library/functions.html#len")
                for v, m in (("3.11", "builtins"), ("3.12", "functions"))]
        self.assertEqual(api_sections(rows)["builtins.len"], {0, 1})
