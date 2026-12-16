import unittest

from src.generation.generate import payload_for
from src.core.pipeline import Pipeline
from src.generation.worked_examples import (
    chainmap_read_gap, trunc_choice_completions, trunc_choice_gap, trunc_literal_verdict, worked_examples,
)
from src.retrieval.query_terms import answer_source_facets
from tests.fixtures import CONFIG, QueueClient, chunk, retriever, verification, verdict
from tests.retrieval.test_api_retrieval import api_chunk


class WorkedExampleTests(unittest.TestCase):
    def test_counter_new_key_and_total_require_all_rules(self):
        question = ("Cho c = collections.Counter({'m': 2, 'n': 1}). Sau c.subtract({'m': 5, 'p': 2}), "
                    "số đếm của m, n, p là bao nhiêu? c.total() bằng bao nhiêu?")
        docs = [dict(api_chunk("zero", "collections.Counter"), text="count of a missing element is zero"),
                dict(api_chunk("sub", "collections.Counter.subtract"), text="subtracts counts instead of replacing them"),
                dict(api_chunk("sum", "collections.Counter.total"), text="Compute the sum of the counts.")]
        versions = ["3.11"]
        expected = worked_examples(question, versions, docs)["collections.Counter"]
        self.assertEqual(expected["counts"], {"m": -3, "n": 1, "p": -2})
        self.assertEqual(expected["total"], -4)
        self.assertFalse(worked_examples(question, versions, docs[1:]))
        self.assertFalse(worked_examples(question.replace("c.total()", "C.total()"), versions, docs))
        draft = {"status": "answer", "claims": [
            {"text": "Số đếm của p là -2.", "applies_to": versions, "evidence_ids": ["sub"]},
            {"text": "c.total() tính tổng các số đếm và trả về giá trị -4.",
             "applies_to": versions, "evidence_ids": ["sum"]},
        ]}
        partial = verification(verdict("c1", eid="zero"), verdict("c2", eid="sum"))
        legacy_reply = verification(verdict("c1", eid="sub"), verdict("c2", eid="sum"))
        complete = verification(dict(verdict("c1"), evidence_ids=["sub", "zero"]),
                                dict(verdict("c2"), evidence_ids=["sum", "sub", "zero"]))
        pipe = Pipeline(retriever(docs), QueueClient([draft, complete, partial, legacy_reply]), CONFIG)
        b, c = pipe.run_verified(question, versions)
        self.assertEqual(c["status"], "answer")
        self.assertEqual(b["citation_completions"], {"c1": ["zero"], "c2": ["sub", "zero"]})
        incomplete_verdict = pipe.verify_b(b)
        self.assertEqual(incomplete_verdict["status"], "insufficient_evidence")
        for actual, original in zip(incomplete_verdict["verification"], partial["verdicts"]):
            self.assertEqual(actual["semantic_verdict"], original)
        legacy = dict(b, draft_claims=[dict(claim, claim_id=f"c{i}") for i, claim in enumerate(draft["claims"], 1)])
        rejected = pipe.verify_b(legacy)
        self.assertEqual(rejected["status"], "insufficient_evidence")
        self.assertTrue(all(v["label"] == "insufficient" for v in rejected["verification"]))

        subtract_only = {"status": "answer", "claims": [dict(draft["claims"][1], evidence_ids=["sub"])]}
        pipe = Pipeline(retriever(docs), QueueClient([subtract_only]), CONFIG)
        b = pipe.run(question, versions, "B")
        self.assertEqual(b["citation_completions"], {"c1": ["sum", "zero"]})

    def test_exp2_only_derives_value_for_the_version_of_the_definition(self):
        doc = dict(api_chunk("exp", "math.exp2"), text="Return 2 raised to the power x.")
        q = "math.exp2 có ở Python 3.10 và 3.11 không? math.exp2(-3) trả gì?"
        result = worked_examples(q, ["3.10", "3.11"], [doc])
        self.assertEqual(result["math.exp2"],
                         {"call": "math.exp2(-3)", "result": 0.125, "citations": {"3.11": "exp"}})
        self.assertFalse(worked_examples(q, ["3.10"], [doc]))
        self.assertFalse(worked_examples(q.replace("-3", "-300"), ["3.11"], [doc]))

    def test_exp2_direct_fallback_preserves_the_boundary_for_version_questions(self):
        doc = dict(api_chunk("exp", "math.exp2"), text="Return 2 raised to the power x. New in version 3.11.")
        decline = {"status": "insufficient_evidence", "claims": []}
        client = QueueClient([decline, verification(verdict(label="contradicted", eid="exp")), decline])
        pipe = Pipeline(retriever([doc]), client, CONFIG)
        b, c = pipe.run_verified("Trong Python 3.11, math.exp2(-3) trả về giá trị bao nhiêu?", ["3.11"])
        self.assertEqual(b["claims"][0]["text"], "math.exp2(-3) trả về 0.125.")
        self.assertEqual(c["status"], "answer")
        self.assertEqual(c["verification"][0]["semantic_verdict"]["label"], "contradicted")
        comparison = pipe.run("math.exp2 có ở Python 3.10 và 3.11 không? math.exp2(3) cho kết quả gì?",
                              ["3.10", "3.11"], "B")
        self.assertEqual(comparison["status"], "insufficient_evidence")

    def test_exp2_comparison_uses_history_for_absence_and_definition_for_value(self):
        doc = dict(api_chunk("exp", "math.exp2"), text="Return 2 raised to the power x.")
        note = dict(chunk("synthetic_history", history=True), url=doc["url"], history_targets=["3.10"],
                    text="math.exp2(x)\nNew in version 3.11.")
        draft = {"status": "answer", "claims": [
            {"text": "math.exp2 chưa có trong Python 3.10.", "applies_to": ["3.10"], "evidence_ids": ["synthetic_history"]},
            {"text": "math.exp2(3) trả về 8.0.", "applies_to": ["3.11"], "evidence_ids": ["exp"]},
        ]}
        verifier = verification(verdict("c1", eid="synthetic_history"), verdict("c2", eid="exp"))
        pipeline = Pipeline(retriever([note, doc]), QueueClient([draft, verifier]), CONFIG)
        b, c = pipeline.run_verified("math.exp2 có ở Python 3.10 và 3.11 không? math.exp2(3) cho kết quả gì?",
                                     ["3.10", "3.11"])
        self.assertEqual(b["status"], "answer")
        self.assertNotIn("draft_completions", b)
        self.assertEqual(c["status"], "answer")
        self.assertEqual(c["draft_claims"], b["draft_claims"])

    def test_exp2_comparison_recovers_a_decline_with_reviewed_history(self):
        doc = dict(api_chunk("exp", "math.exp2"), text="Return 2 raised to the power x.")
        note = dict(chunk("synthetic_history", history=True), url=doc["url"], history_targets=["3.10"],
                    text="math.exp2(x)\nNew in version 3.11.")
        decline = {"status": "insufficient_evidence", "claims": []}
        verifier = verification(verdict("c1", eid="synthetic_history"), verdict("c2", eid="exp"))
        pipeline = Pipeline(retriever([note, doc]), QueueClient([decline, verifier]), CONFIG)
        question = "math.exp2 có trong Python 3.10 và 3.11 không? Ở bản có hàm, math.exp2(-3) cho kết quả gì?"

        b, c = pipeline.run_verified(question, ["3.10", "3.11"])

        self.assertEqual(b["draft_completions"], ["c1", "c2"])
        self.assertEqual(b["claims"][0]["applies_to"], ["3.10"])
        self.assertEqual(b["claims"][0]["evidence_ids"], ["synthetic_history"])
        self.assertEqual(b["claims"][1]["text"], "math.exp2(-3) trả về 0.125.")
        self.assertEqual(b["claims"][1]["applies_to"], ["3.11"])
        self.assertEqual(b["claims"][1]["evidence_ids"], ["exp"])
        self.assertEqual(c["status"], "answer")
        self.assertEqual(c["claims"], b["claims"])

    def test_exp2_comparison_corrects_a_bad_draft_when_both_sources_are_present(self):
        doc = dict(api_chunk("exp", "math.exp2"), text="Return 2 raised to the power x.")
        note = dict(chunk("synthetic_history", history=True), url=doc["url"], history_targets=["3.10"],
                    text="math.exp2(x)\nNew in version 3.11.")
        ordinary = dict(doc, chunk_id="ordinary_note", text=note["text"])
        absent = {"text": "math.exp2 chưa có trong Python 3.10.",
                  "applies_to": ["3.10"], "evidence_ids": ["synthetic_history"]}
        result = {"text": "math.exp2(3) trả về 8.0.", "applies_to": ["3.11"], "evidence_ids": ["exp"]}
        question = "math.exp2 có trong Python 3.10 và 3.11 không? Ở bản có hàm, math.exp2(3) cho kết quả gì?"
        variants = {
            "wrong-version citation": [dict(absent, evidence_ids=["ordinary_note"]), result],
            "missing value": [absent],
            "wrong value": [absent, dict(result, text="math.exp2(3) trả về 9.0.")],
        }
        for variant, claims in variants.items():
            with self.subTest(variant=variant):
                draft = {"status": "answer", "claims": claims}
                checked = verification(verdict("c1", eid="synthetic_history"), verdict("c2", eid="exp"))
                index = retriever([doc, ordinary, note], config=dict(CONFIG, retrieval_ranking="api_anchor_context"))
                pipeline = Pipeline(index, QueueClient([draft, checked]), index.config)

                b, c = pipeline.run_verified(question, ["3.10", "3.11"])

                self.assertEqual(b["status"], "answer")
                self.assertEqual(b["claims"], [dict(absent, claim_id="c1"), dict(result, claim_id="c2")])
                self.assertEqual(b["draft_completions"], ["c1", "c2"])
                self.assertEqual(b["llm_calls"][0]["response"], draft)
                self.assertEqual(c["status"], "answer")
                self.assertEqual(c["draft_claims"], b["draft_claims"])
                self.assertEqual(c["paired_b_run_id"], b["run_id"])

    def test_exp2_comparison_rejects_unreviewed_or_unrelated_history(self):
        doc = dict(api_chunk("exp", "math.exp2"), text="Return 2 raised to the power x.")
        note = dict(chunk("boundary_note"), url=doc["url"], text="math.exp2(x)\nNew in version 3.11.")
        reviewed = dict(chunk("boundary_note", history=True), url=doc["url"], text=note["text"])
        draft = {"status": "answer", "claims": [
            {"text": "math.exp2 chưa có ở Python 3.10.", "applies_to": ["3.10"], "evidence_ids": ["boundary_note"]},
            {"text": "math.exp2(3) trả về 8.0.", "applies_to": ["3.11"], "evidence_ids": ["exp"]},
        ]}
        question = "math.exp2 có trong Python 3.10 và 3.11 không? Ở bản có hàm, math.exp2(3) cho kết quả gì?"
        for passage in (note, dict(reviewed, history_targets=["3.11"]),
                        dict(reviewed, text="math.exp2(x)\nNew in version 3.11: The x parameter.")):
            with self.subTest(passage=passage):
                pipeline = Pipeline(retriever([passage, doc]), QueueClient([draft]), CONFIG)
                b, c = pipeline.run_verified(question, ["3.10", "3.11"])

                self.assertEqual(b["status"], "insufficient_evidence")
                self.assertEqual(b["claims"], [])
                self.assertEqual(b["llm_calls"][0]["response"], draft)
                self.assertEqual(c["status"], "insufficient_evidence")
                self.assertEqual(c["paired_b_run_id"], b["run_id"])

    def test_zip_strict_uses_the_exception_rule_for_each_requested_version(self):
        question = "Với hai danh sách [8, 9] và ['k'], ép zip thành list ở chế độ mặc định hoặc strict=True thì sao?"
        rule = ("zip() returns an iterator of tuples. It stops when the shortest iterable is exhausted. "
                "With strict=True it raises a ValueError if one iterable is exhausted before the others.")
        self.assertEqual(self.evaluate(question, "zip", rule),
                         {"list(zip(...))": "[(8, 'k')]", "list(zip(..., strict=True))": "ValueError"})
        self.assertEqual(self.evaluate(question.replace("[8, 9]", "[8]"), "zip", rule),
                         {"list(zip(...))": "[(8, 'k')]", "list(zip(..., strict=True))": "[(8, 'k')]"})
        self.assertIsNone(self.evaluate(question, "zip", rule, versions=("3.10", "3.11")))
        self.assertIsNone(self.evaluate(question, "zip", rule.split("With strict")[0]))

    def test_divmod_integer_result_and_remainder_sign(self):
        rule = "For integers, the result is the same as (a // b, a % b)."
        for q, expected, sign in (("divmod(-17, 5)", "(-4, 3)", "dương"),
                                  ("divmod(17, -5)", "(-4, -3)", "âm"),
                                  ("divmod(-20, 5)", "(-4, 0)", "bằng 0")):
            self.assertEqual(self.evaluate(q, "divmod", rule), {q: expected, "dấu của số dư": sign})
        self.assertIsNone(self.evaluate("divmod(1, 0)", "divmod", rule))
        self.assertIsNone(self.evaluate("divmod(1.5, 2)", "divmod", rule))

    def test_rsplit_preserves_exact_delimiter_limit_and_order(self):
        rule = "using sep as the delimiter string. At most maxsplit splits are done, the rightmost ones."
        result = self.evaluate("str.rsplit áp dụng lên 'a::b::c' với sep='::' và maxsplit=1 trả gì?",
                               "str.rsplit", rule)
        self.assertEqual(result, {"'a::b::c'.rsplit('::', 1)": "['a::b', 'c']"})
        self.assertIsNone(self.evaluate("str.rsplit áp dụng lên 'aA' với sep='a' và maxsplit=1+2 trả gì?",
                                        "str.rsplit", rule))

    def test_accumulate_initial_with_contiguous_definition_in_each_version(self):
        first = "func=operator.add\n    total = initial\n"
        second = "    yield total\n    for element in it:\n        total = func(total, element)\n        yield total"
        docs = []
        for version in ("3.10", "3.11"):
            end = 0
            for i, text in enumerate((first, second)):
                doc = api_chunk(f"acc-{version}-{i}", "itertools.accumulate", version)
                docs.append(dict(doc, source_id=f"acc-{version}", parent_id="definition",
                                 text=text, parent_start=end, parent_end=end + len(text)))
                end += len(text)
        for call, values in (
                ("itertools.accumulate([-6, -4, -9], max, initial=-8)", [-8, -6, -4, -4]),
                ("itertools.accumulate([], min, initial=12)", [12]),
                ("itertools.accumulate([2, -3, 4], initial=5)", [5, 7, 4, 8]),
                ("itertools.accumulate([2, 0, -2], operator.mul, initial=3)", [3, 6, 0, 0]),
        ):
            with self.subTest(call=call):
                payload = payload_for(call, ["3.10", "3.11"], docs)
                result = payload["worked_examples"]["itertools.accumulate"]
                self.assertEqual(result["dãy giá trị"], values)
                self.assertEqual(result["số giá trị"], len(values))
        self.assertFalse(worked_examples(call, ["3.10", "3.11"], docs[:-1]))
        separated = dict(docs[-1], parent_id="another section")
        self.assertFalse(worked_examples(call, ["3.10", "3.11"], docs[:-1] + [separated]))
        self.assertFalse(worked_examples(call.replace("operator.mul", "custom"), ["3.11"], docs))

    def evaluate(self, question, api, text, versions=("3.11",)):
        doc = dict(api_chunk("proof", api), text=text)
        return worked_examples(question, versions, [doc]).get(api)

    def test_trunc_only_uses_a_literal_and_version_eligible_rule(self):
        args = ("math.trunc(-6.875)", "math.trunc", "This rounds toward 0.")
        self.assertEqual(self.evaluate(*args), {"math.trunc(-6.875)": -6})
        self.assertIsNone(self.evaluate(*args, versions=("3.10", "3.11")))
        self.assertIsNone(self.evaluate(args[0].replace(")", "*2)"), *args[1:]))

    def test_base64_checks_both_rules_and_canonical_padding(self):
        q = """base64.b64decode b"Qg==$" mặc định và validate?"""
        api = "base64.b64decode"
        rules = "discarded prior to the padding check. These characters result in a binascii.Error."
        self.assertEqual(list(self.evaluate(q, api, rules).values()), ["b'B'", "binascii.Error"])
        self.assertIsNone(self.evaluate(q, api, "discarded prior to the padding check"))
        self.assertIsNone(self.evaluate(q.replace("Qg==$", "Q==$"), api, rules))

    def test_trunc_verdict_only_for_whole_equality_with_eligible_citation(self):
        docs = {"p": dict(api_chunk("p", "math.trunc"), text="This rounds toward 0.")}
        claim = {"text": "math.trunc(-8.625) cho kết quả -8", "applies_to": ["3.11"], "evidence_ids": ["p"]}
        self.assertEqual(trunc_literal_verdict(claim, docs)["label"], "supported")
        self.assertEqual(trunc_literal_verdict(dict(claim, text="Áp dụng " + claim["text"]), docs)["label"], "supported")
        self.assertEqual(trunc_literal_verdict(dict(claim, text="math.trunc(-8.625) = -9"), docs)["label"], "contradicted")
        self.assertIsNone(trunc_literal_verdict(dict(claim, applies_to=["3.10"]), docs))
        self.assertIsNone(trunc_literal_verdict(dict(claim, text=claim["text"] + " và luôn trả float"), docs))

    def test_trunc_choices_expect_an_answer_for_the_given_number(self):
        docs = [dict(api_chunk("p", "math.trunc"), text="This rounds toward 0.")]
        question = "math.trunc(-2.75) trả về -2 hay -3?"
        for text, missing in (("Với số âm, math.trunc làm tròn về 0.", True),
                              ("Với -2.75, hàm làm tròn về 0.", True),
                              ("Hàm trả về -2.", False),
                              ("Phương án đầu tiên.", False)):
            claim = {"text": text, "applies_to": ["3.11"]}
            self.assertEqual(bool(trunc_choice_gap(question, ["3.11"], [claim], docs)), missing)

    def test_mode_b_completes_only_missing_versions_with_their_own_sources(self):
        docs = [dict(api_chunk(f"trunc-{v}", "math.trunc", v), text="This rounds toward 0.")
                for v in ("3.10", "3.11")]
        draft = {"status": "answer", "claims": [
            {"text": "math.trunc(-0.75) trả về 0.", "applies_to": ["3.10"], "evidence_ids": ["trunc-3.10"]},
            {"text": "Hàm làm tròn về 0.", "applies_to": ["3.11"], "evidence_ids": ["trunc-3.11"]},
        ]}
        response = verification(verdict("c1", eid="trunc-3.10"), verdict("c2", eid="trunc-3.11"),
                                verdict("c3", eid="trunc-3.11"))
        pipeline = Pipeline(retriever(docs), QueueClient([draft, response]), CONFIG)
        b = pipeline.run("math.trunc(-0.75) trả về -1 hay 0?", ["3.10", "3.11"], "B")
        self.assertEqual(b["status"], "answer")
        self.assertEqual(b["draft_completions"], ["c3"])
        self.assertEqual(b["claims"][-1], {"claim_id": "c3", "text": "math.trunc(-0.75) trả về 0.",
                                         "applies_to": ["3.11"], "evidence_ids": ["trunc-3.11"]})
        c = pipeline.verify_b(b)
        self.assertEqual(c["status"], "answer")
        self.assertEqual(c["draft_claims"], b["draft_claims"])

    def test_trunc_does_not_complete_a_result_of_another_operation_or_a_conflicting_draft(self):
        docs = [dict(api_chunk("p", "math.trunc"), text="This rounds toward 0.")]
        question = "math.trunc(+4.5) trả về 5 hay 4?"
        versions = ["3.11"]
        for q, text, expected in (
            (question, "math.trunc bỏ phần lẻ.", True),
            (question, "math.trunc(+4.5) trả về 5.", False),
            (question, "Con số đầu tiên.", False),
            (question.replace(") trả", ") + 1 trả"), "math.trunc bỏ phần lẻ.", False),
            (question.replace("5 hay 4", "5 hay 6"), "math.trunc bỏ phần lẻ.", False),
        ):
            claim = {"text": text, "applies_to": versions}
            self.assertEqual(bool(trunc_choice_completions(q, versions, [claim], docs)), expected)
        self.assertFalse(trunc_choice_completions(question, ["3.10"], [], docs))

    def test_chainmap_uses_view_order_and_reads_before_writing(self):
        q = 'a={"k":1} và b={"k":8}, ChainMap(b, a), đọc k rồi gán k=4 qua view.'
        rules = "Lookups search the underlying mappings successively. Writes, updates, and deletions only operate on the first mapping."
        result = self.evaluate(q, "collections.ChainMap", rules)
        self.assertEqual(result["đọc k trước khi gán"], 8)
        self.assertEqual(result["từ điển sau khi gán"], {"a": {"k": 1}, "b": {"k": 4}})
        self.assertIsNone(self.evaluate(q.replace("k=4", "k=4+1"), "collections.ChainMap", rules))
        self.assertIsNone(self.evaluate(q.replace("k=4", "K=4"), "collections.ChainMap", rules))

    def test_named_chainmap_read_then_write_requests_lookup_source(self):
        facets = answer_source_facets("collections.ChainMap(x, y), đọc k rồi gán k=8 qua view?")
        self.assertIn("lookups search the underlying mappings", facets["collections.ChainMap"])

    def test_write_only_draft_omits_initial_read(self):
        q = 'a={"x":1} và b={"y":3}, ChainMap(a,b), đọc y rồi gán y=9 qua view.'
        doc = dict(api_chunk("p", "collections.ChainMap"), text="Lookups search the underlying mappings successively. Writes, updates, and deletions only operate on the first mapping.")
        for wording, missing in (("Gán y=9 vào a và giữ nguyên b.", True),
                                 ("Tra y được ba từ b trước khi gán y=9 vào a.", False),
                                 ("Giá trị là 3. Ghi vào a.", False)):
            self.assertEqual(bool(chainmap_read_gap(q, ["3.11"], [{"text": wording, "applies_to": ["3.11"]}], [doc])), missing)
