import unittest

from src.generation.literal_examples import fill_direct_isqrt, fill_sqrt_check, literal_examples, literal_verdict
from src.core.pipeline import Pipeline
from tests.fixtures import CONFIG, QueueClient, chunk, retriever, verification, verdict


ISQRT = "This is the floor of the exact square root of n."
TAKE = "Make an iterator that returns elements from the iterable as long as the predicate is true."
DROP = "Make an iterator that drops elements from the iterable as long as the predicate is true; afterwards, returns every element."
COMPRESS = ("Make an iterator that filters elements from data returning only those that have a corresponding element in "
            "selectors that evaluates to True. Stops when either the data or selectors iterables has been exhausted.")
ZIP_OPEN = "Aggregates elements from each of the iterables. Missing values are filled-in with fillvalue."
ZIP_END = "Iteration continues until the longest iterable is exhausted.\n        yield tuple(values)"
PARTITION = ("Split the string at the first occurrence of sep, and return a 3-tuple containing "
             "the part before the separator, the separator itself, and the part after the separator. "
             "If the separator is not found, return a 3-tuple containing the string itself, followed by two empty strings.")
RPARTITION = ("Split the string at the last occurrence of sep, and return a 3-tuple containing "
              "the part before the separator, the separator itself, and the part after the separator. "
              "If the separator is not found, return a 3-tuple containing two empty strings, followed by the string itself.")


def source(cid, api, text, version="3.11", *, history=False):
    module = api.split(".")[0]
    page = "stdtypes" if module == "str" else module
    return dict(chunk(cid, version, history), module=module,
                url=f"https://docs.python.org/{version}/library/{page}.html#{api}",
                text=f"{api}\n{text}")


class LiteralExamplesTests(unittest.TestCase):
    def test_sqrt_false_premise_after_decline(self):
        question = "Trong Python 3.11, math.sqrt(9) có trả về 81 không?"
        docs = [source("root", "math.sqrt", "Return the square root of x .")]
        client = QueueClient([{"status": "insufficient_evidence", "claims": []}])
        record = Pipeline(retriever(docs), client, CONFIG).run(question, ["3.11"])
        self.assertEqual(record["status"], "answer")
        self.assertEqual(client.calls[0]["payload"]["literal_examples"][0]["result"], "3.0")
        claim = record["claims"][0]
        self.assertEqual(claim["text"], "math.sqrt(9) trả về 3.0.")
        self.assertEqual(literal_verdict(claim, {"root": docs[0]})["label"], "supported")

    def test_sqrt_requires_exact_input_and_versioned_rule(self):
        q = "math.sqrt(16) có trả về 4 không?"
        docs = [source("root", "math.sqrt", "Return the square root of x.")]
        self.assertEqual(fill_sqrt_check(q, ["3.11"], docs)["text"], "math.sqrt(16) trả về 4.0.")
        for arg in ("-1", "2", "True", "4*4", "f()", "10" * 10):
            self.assertIsNone(fill_sqrt_check(q.replace("16", arg), ["3.11"], docs))
        self.assertIsNone(fill_sqrt_check(q, ["3.10"], docs))
        self.assertIsNone(fill_sqrt_check(q, ["3.11"], [dict(docs[0], text="math.sqrt(x)")]))
        self.assertIsNone(fill_sqrt_check(q + " Giải thích.", ["3.11"], docs))

    def test_recorded_question_forms(self):
        cases = (
            ("math.isqrt(63) trả về 7 hay 8?", [source("sqrt", "math.isqrt", ISQRT)], ["7"]),
            ("Với điều kiện x < 4 và dãy [1, 5, 2, 3], itertools.takewhile và "
             "itertools.dropwhile mỗi cái phát ra dãy nào?",
             [source("take", "itertools.takewhile", TAKE), source("drop", "itertools.dropwhile", DROP)],
             ["[1]", "[5, 2, 3]"]),
            ("Với chuỗi 'abc' không có dấu gạch ngang, str.partition và str.rpartition trả về bộ ba nào?",
             [source("left", "str.partition", PARTITION), source("right", "str.rpartition", RPARTITION)],
             ["('abc', '', '')", "('', '', 'abc')"]),
            ("itertools.compress(['w', 'x', 'y', 'z'], [0, 1, 1]) phát ra phần tử nào theo thứ tự?",
             [source("compress", "itertools.compress", COMPRESS)], ["['x', 'y']"]),
            ("itertools.zip_longest([1], [5, 6, 7], fillvalue=0) phát ra các tuple nào?",
             [source("zip-open", "itertools.zip_longest", ZIP_OPEN),
              source("zip-end", "itertools.zip_longest", ZIP_END)], ["[(1, 5), (0, 6), (0, 7)]"]),
        )
        for question, docs, expected in cases:
            with self.subTest(question=question):
                examples = literal_examples(question, ["3.11"], docs)
                self.assertEqual([example["result"] for example in examples], expected)
                self.assertEqual({eid for example in examples for eid in example["citations"]["3.11"]},
                                 {doc["chunk_id"] for doc in docs})
                self.assertEqual(literal_examples(question, ["3.10", "3.11"], docs), [])

    def test_direct_calls_use_their_literals_and_only_the_requested_operation(self):
        docs = [source("left", "str.partition", PARTITION), source("right", "str.rpartition", RPARTITION),
                source("take", "itertools.takewhile", TAKE), source("drop", "itertools.dropwhile", DROP)]
        cases = (
            ("'a-(b)-c'.partition('-') trả về gì?", "('a', '-', '(b)-c')"),
            ("str.rpartition('a-(b)-c', '-') trả về gì?", "('a-(b)', '-', 'c')"),
            ("list(itertools.takewhile(lambda n: n >= 0, [0, 2, -1, 3])) bằng gì?", "[0, 2]"),
            ("itertools.dropwhile(lambda n: n != 0, [1, 0, 3]) phát ra dãy nào?", "[0, 3]"),
            ("itertools.dropwhile(lambda n: n >= 0, [0, 2]) phát ra dãy nào?", "[]"),
        )
        for question, expected in cases:
            with self.subTest(question=question):
                self.assertEqual(literal_examples(question, ["3.11"], docs)[0]["result"], expected)
        for question in (
            "'a-b'.partition('') trả về gì?",
            "'a-b'.partition('-')[0] trả về gì?",
            "'a-b'.partition('-') trả về gì sau khi đảo thứ tự?",
            "list(itertools.takewhile(lambda n: n < limit, [1, 2])) bằng gì?",
            "list(itertools.takewhile(lambda n: n < 0 or True, [1, 2])) bằng gì?",
            "list(itertools.takewhile(lambda n: compare(n), [1, 2])) bằng gì?",
            "list(itertools.takewhile(lambda n: n < 2, [x for x in values])) bằng gì?",
            r"Với chuỗi '\xG' không có dấu gạch ngang, str.partition và str.rpartition trả về bộ ba nào?",
        ):
            with self.subTest(question=question):
                self.assertEqual(literal_examples(question, ["3.11"], docs), [])

    def test_zip_proof_requires_the_default_rule_only_when_omitted(self):
        api = "itertools.zip_longest"
        docs = [source("open", api, ZIP_OPEN), source("end", api, ZIP_END)]
        question = "itertools.zip_longest([1], [5, 6]) phát ra gì?"
        self.assertEqual(literal_examples(question, ["3.11"], docs), [])
        examples = literal_examples(question, ["3.11"], [*docs, source("default", api, "Fillvalue defaults to None.")])
        self.assertEqual(examples[0]["result"], "[(1, 5), (None, 6)]")
        self.assertEqual(examples[0]["citations"], {"3.11": ["open", "end", "default"]})
        self.assertEqual(literal_examples(question.replace("])", "], fillvalue=None)"), ["3.11"], docs[:-1]), [])
        self.assertEqual(literal_examples(question.replace("])", "], fillvalue=None)"), ["3.11"], docs)[0]["result"],
                         "[(1, 5), (None, 6)]")

    def test_sources_must_be_ordinary_and_split_passages_must_be_adjacent(self):
        question = "math.isqrt(17) trả về gì?"
        first_text = "This is the floor of the exact "
        last_text = "square root of n."
        first = dict(source("head", "math.isqrt", first_text), parent_start=0, parent_end=len(first_text),
                     parent_id="definition", source_sha256="matching-sha")
        last = dict(source("tail", "math.isqrt", last_text), parent_start=len(first_text),
                    parent_end=len(first_text + last_text), parent_id="definition", source_sha256="matching-sha")
        self.assertEqual(literal_examples(question, ["3.11"], [last, first])[0]["citations"],
                         {"3.11": ["head", "tail"]})
        for unsuitable in (dict(last, parent_start=last["parent_start"] + 1),
                           dict(last, parent_id="other"), dict(last, evidence_role="history_note"),
                           dict(last, url=last["url"].replace("math.html", "cmath.html"))):
            self.assertEqual(literal_examples(question, ["3.11"], [first, unsuitable]), [])

    def test_verdict_requires_claim_citations_and_preserves_result_types_and_order(self):
        docs = [source("select", "itertools.compress", COMPRESS), source("sqrt", "math.isqrt", ISQRT)]
        by_id = {doc["chunk_id"]: doc for doc in docs}
        template = {"applies_to": ["3.11"], "evidence_ids": ["select"]}
        call = "itertools.compress(['x', 'y', 'z'], [1, 1])"
        for text, expected in (
            (f"list({call}) == ['x', 'y'].", "supported"),
            (f"{call} phát ra ['y', 'x'].", "contradicted"),
            (f"list({call}) trả về ('x', 'y').", "contradicted"),
            (f"{call} trả về ['x', 'y'].", None),
            (f"{call} phát ra 'x'.", None),
        ):
            with self.subTest(text=text):
                result = literal_verdict(dict(template, text=text), by_id)
                self.assertEqual(result and result["label"], expected)
        self.assertIsNone(literal_verdict(dict(template, text="math.isqrt(9) trả về 3."), by_id))
        self.assertIsNone(literal_verdict(dict(template, applies_to=["3.10"], text=f"list({call}) == ['x', 'y']."), by_id))
        self.assertEqual(literal_verdict(dict(template, evidence_ids=["sqrt"], text="math.isqrt(1) trả về True."),
                                         by_id)["label"], "contradicted")

    def test_pipeline_fills_direct_isqrt_and_overrides_an_incorrect_verdict(self):
        versions = ["3.10", "3.11"]
        docs = [source(version, "math.isqrt", ISQRT, version) for version in versions]
        question = "math.isqrt(63) trả về 7 hay 8?"
        decline = {"status": "insufficient_evidence", "claims": []}
        semantic = verification(dict(verdict(label="contradicted"), evidence_ids=versions))
        client = QueueClient([decline, semantic])
        pipeline = Pipeline(retriever(docs), client, CONFIG)
        b, c = pipeline.run_verified(question, versions)
        self.assertEqual(b["status"], "answer")
        self.assertEqual(b["draft_completions"], ["c1"])
        self.assertEqual(b["draft_claims"][0]["text"], "math.isqrt(63) trả về 7.")
        self.assertEqual(c["status"], "answer")
        self.assertEqual(c["verification"][0]["semantic_verdict"]["label"], "contradicted")
        self.assertEqual(len(client.calls), 2)
        for call in client.calls:
            self.assertEqual(call["payload"]["literal_examples"][0]["result"], "7")
        self.assertIsNone(fill_direct_isqrt(question, versions, docs[1:]))
        self.assertIsNone(fill_direct_isqrt(question.replace("7 hay 8", "8 hay 9"), versions, docs))
        self.assertIsNone(fill_direct_isqrt(question + " Giải thích vì sao.", versions, docs))

    def test_pipeline_rejects_a_wrong_literal_even_if_the_verifier_accepts_it(self):
        api = "itertools.zip_longest"
        docs = [source("open", api, ZIP_OPEN), source("end", api, ZIP_END)]
        call = "itertools.zip_longest([1], [5, 6], fillvalue=0)"
        draft = {"status": "answer", "claims": [{"text": f"list({call}) trả về [(1, 5), (1, 6)].",
                 "applies_to": ["3.11"], "evidence_ids": ["open", "end"]}]}
        semantic = verification(verdict(eid="open"))
        pipeline = Pipeline(retriever(docs), QueueClient([draft, semantic]), CONFIG)
        b, c = pipeline.run_verified(f"{call} phát ra gì?", ["3.11"])
        self.assertEqual(b["status"], "answer")
        self.assertEqual(c["status"], "insufficient_evidence")
        self.assertEqual(c["verification"][0]["label"], "contradicted")
        self.assertEqual(c["verification"][0]["evidence_ids"], ["open", "end"])
