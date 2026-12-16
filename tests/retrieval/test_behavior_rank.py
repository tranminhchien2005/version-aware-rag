import unittest

from src.retrieval.api_discovery import DefinitionIndex


class BehaviorRankTests(unittest.TestCase):
    def test_behavior_breaks_ties_only_when_enabled(self):
        index = DefinitionIndex([], {})
        cases = [
            (("check", "regular file"), "read regular file", "valid return true for a regular file"),
            (("encode", "binary data"), "read binary data", "save serialize binary data"),
            (("decode", "binary data"), "read binary data", "load deserialize binary data"),
        ]
        for terms, first, second in cases:
            with self.subTest(terms=terms):
                index.intros = {0: f" {first} ", 1: f" {second} "}
                self.assertEqual(index.coverage(terms, [0, 1]), [0, 1])
                self.assertEqual(index.coverage(terms, [0, 1], behavior=True), [1, 0])
                self.assertEqual(index.coverage(terms, [0], behavior=True), [0])

    def test_iterator_needs_matching_operation(self):
        index = DefinitionIndex([], {})
        index.intros = {0: " stream return an iterator ", 1: " ifilter make an iterator "}
        terms = ("iterator", "filter")
        self.assertEqual(index.coverage(terms, [0, 1]), [])
        self.assertEqual(index.coverage(terms, [0, 1], behavior=True), [1])

    def test_generic_boolean_return_is_insufficient(self):
        index = DefinitionIndex([], {})
        index.intros = {0: " empty return true if empty "}
        self.assertEqual(index.coverage(("check", "regular file"), [0], behavior=True), [])
