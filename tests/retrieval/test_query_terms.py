import unicodedata
import unittest
from unittest.mock import Mock

import numpy as np

from src.retrieval.query_terms import (QUERY_EXPANSION_CONFIG, VI_API_HINTS, VI_TECHNICAL_TERMS,
                             affix_source_facets, english_query_terms, expand_vietnamese_query)
from tests.fixtures import CONFIG, chunk, retriever
from tests.retrieval.test_api_retrieval import api_chunk


QUESTION = "Biểu thức chính quy phải khớp toàn bộ chuỗi hay không?"
SUPPLEMENT = "regular expression match whole string"


class VietnameseQueryTermsTests(unittest.TestCase):
    def test_wait_for_timeout_comparison_keeps_the_exception_from_each_version(self):
        versions = ["3.10", "3.11"]
        docs = [api_chunk(f"{v}-{i}", "asyncio.wait_for", v) for v in versions for i in range(10)]
        for version, exception in zip(versions, ("asyncio.TimeoutError", "TimeoutError")):
            docs.append(dict(api_chunk(version, "asyncio.wait_for", version),
                             text=f"If a timeout occurs, it cancels the task and raises {exception} ."))
        config = dict(CONFIG, retrieval_ranking="api_anchor_context", retrieval_query_expansion=VI_API_HINTS)
        index = retriever(docs, config=config)
        for mode in ("A", "B"):
            rows = index.search("Khi hết thời gian chờ, asyncio.wait_for() phát sinh ngoại lệ nào?", versions, mode)
            self.assertTrue(set(versions) <= {row["chunk_id"] for row in rows})

    def test_affix_lookup_reserves_both_definitions_in_each_requested_version(self):
        versions = ("3.10", "3.11")
        definitions = {
            "str.removeprefix": "If the string starts with the prefix string, return the remainder.",
            "str.lstrip": "Return a copy of the string with leading characters removed.",
            "str.removesuffix": "If the string ends with the suffix string, return the remainder.",
            "str.rstrip": "Return a copy of the string with trailing characters removed.",
            "bytes.removesuffix": "If the binary data ends with the suffix string, return the remainder.",
            "bytes.rstrip": "Return a copy with specified trailing bytes removed.",
        }
        distractors = [chunk(f"decoy-{version}-{i}", version) for version in versions for i in range(5)]
        distractors.extend(api_chunk(f"bytes-{version}", "bytes", version) for version in versions)
        docs = [dict(api_chunk(f"{version}-{name}", name, version), text=body)
                for version in versions for name, body in definitions.items()]
        config = dict(CONFIG, retrieval_ranking="api_anchor_context", retrieval_query_expansion=VI_API_HINTS)
        searcher = retriever(distractors + docs, [[1., 0.]] * len(distractors) + [[0., 1.]] * len(docs), config)
        cases = (
            ("Cắt nguyên cụm mở đầu của chuỗi khác gì bỏ ký tự đầu theo tập ký tự?",
             ("3.11",), ("str.removeprefix", "str.lstrip")),
            ("Bỏ hậu tố của đối tượng bytes khác gì bỏ byte cuối theo tập byte?",
             versions, ("bytes.removesuffix", "bytes.rstrip")),
        )
        for question, requested, names in cases:
            with self.subTest(question=question):
                rows = searcher.search(question, list(requested), "B")
                expected = [f"{version}-{name}" for name in names for version in requested]
                self.assertEqual([row["chunk_id"] for row in rows[:len(expected)]], expected)
                self.assertTrue(all(row["source_version"] in requested for row in rows))

        # A named unrelated method retains priority over descriptive clues.
        rows = searcher.search("str.rstrip() " + cases[0][0], ["3.11"], "B")
        self.assertEqual(rows[0]["chunk_id"], "3.11-str.rstrip")

    def test_affix_pair_requires_two_operations_with_one_side_and_operand_type(self):
        for question in (
            "Làm sao bỏ ký tự đầu theo tập ký tự?",
            "Bỏ đúng tiền tố của chuỗi thế nào?",
            "Bỏ đúng tiền tố khác gì bỏ ký tự ở cuối theo tập ký tự?",
            "Với str và bytes, bỏ tiền tố khác gì bỏ ký tự đầu theo tập ký tự?",
            "Với chuỗi và bytes, bỏ đúng tiền tố khác gì bỏ theo tập ký tự đầu?",
        ):
            with self.subTest(question=question):
                self.assertEqual(affix_source_facets(question), {})

    def test_zip_strict_retrieves_rules_even_with_other_bare_symbols(self):
        docs = [api_chunk("list", "list"), api_chunk("true", "True")]
        docs += [api_chunk(f"zip-example-{i}", "zip") for i in range(4)]
        docs += [dict(api_chunk("short", "zip"), text="zip() stops when the shortest iterable is exhausted."),
                 dict(api_chunk("strict", "zip"), text="It raises a ValueError if one iterable runs out.")]
        docs = [dict(doc, module="builtins") for doc in docs]
        config = dict(CONFIG, retrieval_ranking="api_anchor_context", retrieval_query_expansion=VI_API_HINTS)
        searcher = retriever(docs, [[1., 0.]] * 6 + [[0., 1.]] * 2, config)
        sources = searcher.search("Ép zip thành list với strict=True thì nhận được gì?", ["3.11"], "B")
        self.assertEqual([row["chunk_id"] for row in sources[:2]], ["short", "strict"])

    def test_accumulate_prioritizes_initial_rule_with_explicit_callback(self):
        docs = [api_chunk("callback", "operator.mul")]
        docs += [api_chunk(f"example-{i}", "itertools.accumulate") for i in range(5)]
        docs.append(dict(api_chunk("initial", "itertools.accumulate"),
                         text="The accumulation leads off with the initial value."))
        config = dict(CONFIG, retrieval_ranking="api_anchor_context", retrieval_query_expansion=VI_API_HINTS)
        searcher = retriever(docs, [[1., 0.]] * 6 + [[0., 1.]], config)
        evidence = searcher.search("itertools.accumulate([2, 3], operator.mul, initial=5) trả gì?", ["3.11"], "B")
        self.assertEqual(evidence[0]["chunk_id"], "initial")

    def test_assignment_name_does_not_hide_mapping_view_or_override_an_explicit_api(self):
        docs = [api_chunk("turtle", "turtle.back"), api_chunk("view", "collections.ChainMap")]
        config = dict(CONFIG, retrieval_ranking="api_anchor_context", retrieval_query_expansion=VI_API_HINTS)
        searcher = retriever(docs, config=config)
        query = "Cho back={} và một từ điển khác, view tra theo thứ tự nào?"
        for question, expected in ((query, "view"), ("turtle.back " + query, "turtle")):
            with self.subTest(question=question):
                self.assertEqual(searcher.search(question, ["3.11"], "B")[0]["chunk_id"], expected)

    def test_matches_whole_phrases_and_deduplicates_normalized_text(self):
        question = unicodedata.normalize("NFD", f"{QUESTION.upper()} Biểu thức chính quy không khớp trả về gì?")
        self.assertEqual(english_query_terms(question), SUPPLEMENT + " no match return")
        self.assertEqual(english_query_terms("Đọc tệp với bảng mã UTF-8"),
                         "read file character encoding UTF-8")
        for query in ("đọc tệp và trả về chuỗi", "read a file with metadata", "siêu dữ liệu", "keynote và nanosecond"):
            with self.subTest(query=query):
                self.assertIsNone(english_query_terms(query))

    def test_api_hints_need_multiple_cues_and_preserve_the_unmatched_query(self):
        self.assertEqual(expand_vietnamese_query(QUESTION, api_hints=True),
                         (SUPPLEMENT, ("re.fullmatch",)))
        query = "Kiểm tra biểu thức chính quy trong chuỗi"
        self.assertEqual(expand_vietnamese_query(query, api_hints=True), (english_query_terms(query), ()))
        query = "Tách URL thành các phần, kể cả tham số đường dẫn"
        self.assertEqual(expand_vietnamese_query(query, api_hints=True)[1], ("urllib.parse.urlparse",))

    def test_api_hints_distinguish_opposing_behaviors(self):
        cases = (
            ("Tách URL thành các phần và tách riêng tham số đường dẫn?", ("urllib.parse.urlparse",)),
            ("Tách URL thành các phần mà không tách riêng tham số đường dẫn?", ("urllib.parse.urlsplit",)),
            ("URL hợp lệ có bao gồm tham số đường dẫn không?", ()),
            ("Lấy mẫu ngẫu nhiên có hoàn lại từ một dãy?", ("random.choices",)),
            ("Lấy mẫu ngẫu nhiên không hoàn lại từ một dãy?", ("random.sample",)),
            ("Cần biểu thức chính quy khớp một đoạn bất kỳ, không cần khớp toàn bộ chuỗi?", ("re.search",)),
            ("Biểu thức chính quy không bắt buộc khớp toàn bộ chuỗi?", ()),
        )
        for question, apis in cases:
            with self.subTest(question=question):
                self.assertEqual(expand_vietnamese_query(question, api_hints=True)[1], apis)

    def test_hint_promotes_one_current_definition_and_keeps_semantic_candidates(self):
        docs = [chunk(f"decoy-{i}") for i in range(5)]
        related = [api_chunk("older", "re.fullmatch", "3.10"),
                   api_chunk("target", "re.fullmatch"), api_chunk("spare", "re.fullmatch")]
        docs += [dict(api_chunk("note", "re.fullmatch"), atomic_version_note=True), *related]
        vectors = [[1., 0.]] * 6 + [[0.6, 0.8], [0.6, 0.8], [0., 1.]]
        config = dict(CONFIG, retrieval_ranking="api_anchor_context",
                      **{QUERY_EXPANSION_CONFIG: VI_API_HINTS})
        searcher = retriever(docs, vectors, config)
        for mode in ("B", "C"):
            with self.subTest(mode=mode):
                evidence = searcher.search(QUESTION, ["3.11"], mode)
                self.assertEqual([row["chunk_id"] for row in evidence],
                                 ["target", "decoy-0", "decoy-1", "decoy-2", "decoy-3"])
        comparison = searcher.search(QUESTION, ["3.10", "3.11"], "B")
        self.assertEqual([row["chunk_id"] for row in comparison[:2]], ["older", "target"])

    def test_missing_hint_section_and_wrong_version_keep_semantic_results(self):
        docs = [chunk(f"other-{i}") for i in range(5)]
        docs.append(api_chunk("older", "re.fullmatch", "3.10"))
        config = dict(CONFIG, retrieval_ranking="api_anchor_context", **{QUERY_EXPANSION_CONFIG: VI_API_HINTS})
        searcher = retriever(docs, config=config)
        evidence = searcher.search(QUESTION, ["3.11"], "B")
        self.assertEqual([row["chunk_id"] for row in evidence], [f"other-{i}" for i in range(5)])

    def test_descriptive_lookup_uses_both_vectors_within_the_selected_version(self):
        docs = [chunk(f"decoy-{i}") for i in range(5)]
        docs += [chunk("older", "3.10"), chunk("target")]
        vectors = [[1., 0.]] * 5 + [[0.8, 0.6], [0.6, 0.8]]
        config = dict(CONFIG, retrieval_ranking="api_anchor_context",
                      **{QUERY_EXPANSION_CONFIG: VI_TECHNICAL_TERMS})
        searcher = retriever(docs, vectors, config)
        searcher.embedder.encode = Mock(return_value=np.array([[1., 0.], [0., 1.]]))
        for mode in ("B", "C"):
            with self.subTest(mode=mode):
                evidence = searcher.search(QUESTION, ["3.11"], mode)
                self.assertEqual(evidence[0]["chunk_id"], "target")
                self.assertTrue(all(item["source_version"] == "3.11" for item in evidence))
                searcher.embedder.encode.assert_called_with([QUESTION, SUPPLEMENT])
                self.assertAlmostEqual(evidence[0]["score"], 0.7)

    def test_named_apis_and_disabled_expansion_keep_the_original_query(self):
        doc = api_chunk("exact", "demo.match")
        for q, option in (("demo.match " + QUESTION, VI_API_HINTS),
                          ("match " + QUESTION, VI_API_HINTS),
                          ("unknown.regex " + QUESTION, VI_API_HINTS),
                          ("đọc nguyên tệp", VI_API_HINTS), (QUESTION, None)):
            with self.subTest(question=q, expansion=option):
                searcher = retriever([doc], config=dict(CONFIG, retrieval_ranking="api_anchor_context",
                                                        **{QUERY_EXPANSION_CONFIG: option}))
                searcher.embedder.encode = Mock(wraps=searcher.embedder.encode)
                self.assertEqual(searcher.search(q, ["3.11"], "B")[0]["chunk_id"], "exact")
                searcher.embedder.encode.assert_called_once_with([q])
