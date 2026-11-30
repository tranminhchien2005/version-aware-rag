import copy
import unittest

from src.pipeline import Pipeline
from src.verify import rule_check, validate_verification
from tests.fixtures import CONFIG, QueueClient, chunk, retriever, verdict, verification


HEAD = "An integer flag. This attribute is set based on the default threading mode the "
TAIL = "underlying database library is compiled with."
CLAIM = "demo.flag được thiết lập dựa trên chế độ phân luồng mặc định khi thư viện được biên dịch."


def source(cid, body, offset=0, version="3.11"):
    row = chunk(cid, version)
    row.update(text="demo.flag\n" + body, parent_start=offset, parent_end=offset + len(body),
               url=row["url"] + "#demo.flag", parent_id="parent", source_sha256="source")
    return row


class CitationContinuationTests(unittest.TestCase):
    def setUp(self):
        self.head = source("head", HEAD)
        self.tail = source("tail", TAIL, len(HEAD))

    def check(self, docs, ids, text=CLAIM, label="supported"):
        claim = dict(claim_id="c1", text=text, applies_to=["3.11"], evidence_ids=ids)
        raw = dict(verdict(label=label), evidence_ids=ids)
        rows, _ = validate_verification(verification(raw), [claim], docs, rule_check([claim], docs))
        return rows[0]

    def test_uncited_continuation_blocks_publication_and_preserves_draft(self):
        raw = dict(text=CLAIM, applies_to=["3.11"], evidence_ids=["head"])
        semantic = verdict(eid="head")
        client = QueueClient([dict(status="answer", claims=[raw]), verification(semantic)])
        pipe = Pipeline(retriever([self.head, self.tail]), client, CONFIG)
        b = pipe.run("Python 3.11: demo.flag?", ["3.11"], "B")
        before = copy.deepcopy(b)
        c = pipe.verify_b(b)
        self.assertEqual(c["status"], "insufficient_evidence")
        self.assertEqual(c["verification"][0]["label"], "insufficient")
        self.assertEqual(c["verification"][0]["semantic_verdict"], semantic)
        self.assertEqual(c["verification"][0]["evidence_ids"], ["head"])
        self.assertEqual(c["citations"], [])
        self.assertEqual(c["incremental_usage"]["calls"], 1)
        self.assertEqual(b, before)

    def test_contiguous_or_self_contained_proof_is_retained(self):
        self.assertEqual(self.check([self.tail, self.head], ["tail", "head"])["label"], "supported")
        whole = source("whole", HEAD + TAIL)
        self.assertEqual(self.check([whole], ["whole"])["label"], "supported")
        self.assertEqual(self.check([self.head, whole], ["head", "whole"])["label"], "supported")
        self.assertEqual(self.check([self.head], ["head"], text="demo.flag is an integer flag.")["label"], "supported")
        self.assertEqual(self.check([self.head], ["head"], label="contradicted")["label"], "contradicted")
        self.assertEqual(self.check([whole], ["whole"], label="insufficient")["label"], "insufficient")

    def test_verdict_must_identify_both_halves_even_if_claim_cites_both(self):
        claim = dict(claim_id="c1", text=CLAIM, applies_to=["3.11"], evidence_ids=["head", "tail"])
        verdicts, _ = validate_verification(verification(verdict(eid="head")), [claim],
                                           [self.head, self.tail], {})
        self.assertEqual(verdicts[0]["label"], "insufficient")
        self.assertEqual(verdicts[0]["evidence_ids"], ["head"])

    def test_partial_sentence_with_more_words_or_implicit_subject(self):
        head = source("head", HEAD + "underlying database library is ")
        head["text"] = "Repeated metadata: default threading mode the library is compiled with.\n" + head["text"]
        self.assertEqual(self.check([head], ["head"], text="It depends on the threading mode the library was built with.")["label"],
                         "insufficient")

    def test_missing_half_or_unrelated_continuation_cannot_complete_proof(self):
        self.assertEqual(self.check([self.tail], ["tail"])["label"], "insufficient")
        for changed in (dict(parent_id="other"), dict(source_sha256="other"),
                        dict(url=self.tail["url"] + "_other"), dict(parent_start=len(HEAD) + 1,
                        parent_end=len(HEAD) + len(TAIL) + 1)):
            with self.subTest(changed=changed):
                other = dict(self.tail, **changed)
                self.assertEqual(self.check([self.head, other], ["head", "tail"])["label"], "insufficient")
        old = source("old", TAIL, len(HEAD), version="3.10")
        self.assertNotEqual(self.check([self.head, old], ["head", "old"])["label"], "supported")
