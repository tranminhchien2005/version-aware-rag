import copy
import unittest

from src.generation.citation_continuation import complete_citations
from src.core.pipeline import Pipeline
from src.verification.verify import rule_check, validate_verification
from tests.fixtures import CONFIG, QueueClient, chunk, retriever, verdict, verification


HEAD = "An integer flag. This attribute is set based on the default threading mode the "
TAIL = "underlying database library is compiled with."
CLAIM = "demo.flag được thiết lập dựa trên chế độ phân luồng mặc định khi thư viện được biên dịch."
SQLITE_HEAD = "This attribute is set based on the default threading mode the "
SQLITE_TAIL = "underlying SQLite library is compiled with. The SQLite threading modes are:"
SQLITE_CLAIM = ("Thuộc tính sqlite3.threadsafety được đặt dựa trên chế độ phân luồng mặc định mà "
                "thư viện SQLite bên dưới được biên dịch.")


def source(cid, body, offset=0, version="3.11"):
    row = chunk(cid, version)
    row.update(text="demo.flag\n" + body, parent_start=offset, parent_end=offset + len(body),
               url=row["url"] + "#demo.flag", parent_id="parent", source_sha256="source")
    return row


class CitationContinuationTests(unittest.TestCase):
    def test_zip_strict_requires_both_parts_of_the_exception_rule(self):
        head_text = "It raises a ValueError if one iterable\n"
        url = "https://docs.python.org/3.11/library/functions.html#zip"
        head = dict(source("head", head_text), url=url, module="builtins")
        tail = dict(source("tail", "is exhausted before the others.", len(head_text)), url=url, module="builtins")
        text = "zip() với strict=True báo ValueError nếu một iterable cạn trước các iterable khác."
        self.assertEqual(self.check([head, tail], ["tail"], text=text)["label"], "insufficient")
        claim = dict(claim_id="c1", text=text, applies_to=["3.11"], evidence_ids=["tail"])
        self.assertEqual(complete_citations([claim], [head, tail]), {"c1": ["head"]})
        self.assertEqual(self.check([head, tail], claim["evidence_ids"], text=text)["label"], "supported")
        for passage in (head, tail):
            selected = verdict(eid=passage["chunk_id"])
            rows, _ = validate_verification(verification(selected), [claim], [head, tail], {})
            self.assertEqual(rows[0]["label"], "insufficient")
            self.assertEqual(rows[0]["semantic_verdict"], selected)
        whole = dict(head, chunk_id="whole", text=head["text"] + "is exhausted before the others.",
                     parent_start=None, parent_end=None)
        claim["evidence_ids"].append("whole")
        rows, _ = validate_verification(verification(verdict(eid="whole")), [claim], [head, tail, whole], {})
        self.assertEqual(rows[0]["label"], "supported")
        claim["evidence_ids"] = ["tail"]
        self.assertEqual(complete_citations([claim], [dict(head, parent_id="other"), tail]), {})

    def test_zip_default_verdict_needs_tuple_formation_and_shortest_input(self):
        url = "https://docs.python.org/3.11/library/functions.html#zip"
        tuples = dict(source("tuples", "It returns an iterator of tuples."), url=url, module="builtins")
        shortest = dict(source("shortest", "It stops when the shortest iterable is exhausted."),
                        url=url, module="builtins")
        docs = [tuples, shortest]
        text = "Ở chế độ mặc định, zip() cho kết quả [(8, 'k')] khi ép list."
        for kept, missing in (("shortest", "tuples"), ("tuples", "shortest")):
            with self.subTest(kept=kept):
                claim = dict(claim_id="c1", text=text, applies_to=["3.11"], evidence_ids=[kept])
                self.assertEqual(complete_citations([claim], docs), {"c1": [missing]})
                rows, _ = validate_verification(verification(verdict(eid=kept)), [claim], docs, {})
                self.assertEqual(rows[0]["label"], "insufficient")
        self.assertEqual(self.check(docs, ["tuples", "shortest"], text=text)["label"], "supported")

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

    def sqlite_spans(self):
        url = "https://docs.python.org/3.11/library/sqlite3.html#sqlite3.threadsafety"
        return [dict(source("head", SQLITE_HEAD), url=url),
                dict(source("tail", SQLITE_TAIL, len(SQLITE_HEAD)), url=url)]

    def test_generation_completes_sqlite_citation_and_keeps_raw_reply(self):
        raw = {"status": "answer", "claims": [
            {"text": SQLITE_CLAIM, "applies_to": ["3.11"], "evidence_ids": ["head"]},
        ]}
        semantic = dict(verdict(eid="head"), evidence_ids=["head", "tail"])
        client = QueueClient([raw, verification(semantic)])
        pipeline = Pipeline(retriever(self.sqlite_spans()), client, CONFIG)
        b, c = pipeline.run_verified("SQLite xác định chế độ luồng như thế nào?", ["3.11"])
        self.assertEqual(b["status"], "answer")
        self.assertEqual(b["llm_calls"][0]["response"], raw)
        self.assertEqual(raw["claims"][0]["evidence_ids"], ["head"])
        self.assertEqual(b["citation_completions"], {"c1": ["tail"]})
        self.assertEqual(b["claims"][0]["text"], SQLITE_CLAIM)
        self.assertEqual(b["claims"][0]["evidence_ids"], ["head", "tail"])
        self.assertEqual({d["chunk_id"] for d in b["citations"]}, {"head", "tail"})
        self.assertEqual(c["status"], "answer")
        self.assertEqual(c["claims"], b["claims"])
        self.assertEqual([call["purpose"] for call in client.calls], ["generate", "verify"])

    def test_completion_requires_a_unique_pair_from_the_same_document(self):
        head, tail = self.sqlite_spans()
        cases = ([head], [head, dict(tail, source_sha256="other")],
                 [head, dict(tail, source_id="other")], [head, dict(tail, parent_id="other")],
                 [head, dict(tail, parent_start=tail["parent_start"] + 1)],
                 [head, dict(tail, text=tail["text"].replace("compiled", "configured"))],
                 [head, tail, dict(tail, chunk_id="another_tail")])
        for docs in cases:
            with self.subTest(docs=[d["chunk_id"] for d in docs]):
                claim = dict(claim_id="c1", text=SQLITE_CLAIM, applies_to=["3.11"], evidence_ids=["head"])
                self.assertEqual(complete_citations([claim], docs), {})
                self.assertEqual(claim["evidence_ids"], ["head"])

    def test_completion_leaves_negative_other_version_and_uncited_claims_alone(self):
        docs = self.sqlite_spans()
        cases = (
            (SQLITE_CLAIM.replace("được đặt", "không được đặt"), ["3.11"], ["head"]),
            (SQLITE_CLAIM, ["3.10"], ["head"]),
            (SQLITE_CLAIM, ["3.11"], ["different"]),
            (SQLITE_CLAIM, ["3.11"], ["head", "tail"]),
        )
        for text, versions, ids in cases:
            with self.subTest(text=text, versions=versions, ids=ids):
                claim = dict(claim_id="c1", text=text, applies_to=versions, evidence_ids=ids)
                self.assertEqual(complete_citations([claim], docs), {})
                self.assertEqual(claim["evidence_ids"], ids)
