import unittest

from tests.fixtures import CONFIG, retriever
from tests.retrieval.test_api_retrieval import api_chunk
from src.generation.generate import evidence_for_prompt


class DeprecationContextTests(unittest.TestCase):
    def index(self, deprecated=True, *, definition_parent="p", definition_version="3.11"):
        note = dict(api_chunk("note", "demo.sample"), parent_id="p", atomic_version_note=True,
                    text="Deprecated since version 3.9: In the future, only sequences will be accepted." if deprecated else "An ordinary note.")
        docs = [note] + [api_chunk("filler" + str(i), "demo.sample") for i in range(5)]
        docs += [dict(api_chunk("definition", "demo.sample", definition_version),
                      parent_id=definition_parent, parent_start=0,
                      text="Return values from a sequence or set.")]
        return retriever(docs, [[1., 0.]] * 6 + [[0., 1.]], dict(CONFIG, retrieval_ranking="api_anchor_context"))

    def test_definition_survives_high_scoring_notes_and_examples(self):
        hits = self.index().search("demo.sample", ["3.11"], "B")
        self.assertEqual(hits[0]["chunk_id"], "definition")
        self.assertIn("note", [c["chunk_id"] for c in hits])

    def test_unrelated_parent_and_version_do_not_supply_current_behavior(self):
        for options in ({"definition_parent": "elsewhere"}, {"definition_version": "3.10"}):
            with self.subTest(**options):
                index = self.index(**options)
                ids = [c["chunk_id"] for c in index.search("demo.sample", ["3.11"], "B")]
                self.assertNotIn("definition", ids)

    def test_ordinary_queries_keep_existing_ranking(self):
        ids = [c["chunk_id"] for c in self.index(False).search("demo.sample", ["3.11"], "B")]
        self.assertNotIn("definition", ids)

    def test_notice_metadata_preserves_the_original_text(self):
        note = self.index().chunks[0]
        serialized = evidence_for_prompt([note])[0]
        self.assertEqual(serialized["text"], note["text"])
        self.assertTrue(serialized["lifecycle_notice"]["future_scope"])
        self.assertFalse(serialized["lifecycle_notice"]["notice_alone_proves_current_acceptance_or_rejection"])
        self.assertNotIn("passage_kind", serialized)

    def test_definition_is_identified_without_assigning_a_behavior_verdict(self):
        opening = self.index().chunks[-1]
        serialized = evidence_for_prompt([opening])[0]
        self.assertEqual(serialized["passage_kind"], "definition_opening_read_for_current_behavior")
        self.assertEqual(serialized["text"], opening["text"])
        self.assertNotIn("lifecycle_notice", serialized)
