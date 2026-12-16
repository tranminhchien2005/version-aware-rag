import sqlite3
import unicodedata
import unittest
from unittest.mock import Mock, patch

import numpy as np

from src.retrieval.keyword_index import KeywordIndex, reciprocal_rank_fusion
from src.retrieval.query_terms import (QUERY_EXPANSION_CONFIG, VI_DEFINITION_COMPARE, VI_HYBRID, VI_HYBRID_CONTEXT, VI_SECTION_COMPARE,
                             VI_HYBRID_V2, vietnamese_concepts,
                             VI_TYPED_COMPARE, comparison_api_pair, comparison_clauses, english_keyword_terms,
                             operation_cues, text_codec_pair, described_section, section_facets)
from tests.fixtures import CONFIG, chunk, retriever
from src.retrieval.retrieve import _hybrid_context
from tests.retrieval.test_api_retrieval import api_chunk


QUESTION = "Hàm nào chuẩn hóa chuỗi Unicode?"
HYBRID_CONFIG = dict(CONFIG, retrieval_ranking="api_anchor_context", **{QUERY_EXPANSION_CONFIG: VI_HYBRID})


class KeywordRetrievalTests(unittest.TestCase):
    def test_v2_accents_and_unaccented_ambiguity(self):
        question = "Hàm nào tính giai thừa của số nguyên?"
        for q in (question, unicodedata.normalize("NFD", question), "HAM NAO tinh giai thua cua so nguyen?"):
            self.assertEqual(vietnamese_concepts(q), ("factorial", "integer", "function"))
        for q in ("Trong Python có hàm nào giải mã Base64?", "Trong Python co ham nao giai ma Base64?"):
            self.assertEqual(vietnamese_concepts(q), ("decode", "Base64", "function"))
        self.assertFalse(vietnamese_concepts("How to decode Base64 into Unicode?"))

    def test_v2_keeps_original_hit_in_same_section_before_cutoff(self):
        docs = [dict(chunk(str(i)), parent_id=str(i)) for i in range(7)]
        docs[6]["parent_id"] = docs[1]["parent_id"]
        selected, extra = _hybrid_context(docs, list(range(5)), [5, 6, 0], lambda i: True)
        self.assertEqual(selected, [0, 1, 2, 3, 6])
        self.assertEqual(extra, [4, 5])

    def test_v2_neighbors_require_verifiable_contiguity_and_available_budget(self):
        docs = [chunk(str(i)) for i in range(7)]
        for i in (4, 5, 6):
            docs[i].update(parent_id="p", parent_start=i, parent_end=i+1, source_sha256="source")
        config = dict(HYBRID_CONFIG, retrieval_query_expansion=VI_HYBRID_V2)
        searcher = retriever(docs, config=config)
        with patch.object(searcher.keyword_index, "search", return_value=[0, 1, 2, 3, 4]):
            def ids():
                return [x["chunk_id"] for x in searcher.search(QUESTION, ["3.11"], "B")]
            self.assertEqual(ids(), list("012345"))
            with patch.object(searcher.embedder, "token_count", side_effect=lambda text: text.count('"chunk_id"')), \
                    patch.dict(config, context_tokens_single=5):
                self.assertEqual(ids(), list("01234"))
            docs[5]["source_sha256"] = "different"
            self.assertEqual(ids(), list("01234"))

    def test_v2_explicit_apis_bypass_keyword_search(self):
        config = dict(HYBRID_CONFIG, retrieval_query_expansion=VI_HYBRID_V2)
        searcher = retriever([api_chunk("named", "example.normalize")], config=config)
        with patch.object(searcher.keyword_index, "search", side_effect=AssertionError):
            self.assertEqual(searcher.search("example.normalize chuẩn hóa chuỗi Unicode?", ["3.11"], "B")[0]["chunk_id"], "named")

    def test_character_and_separator_paraphrases_require_document_context(self):
        for question, sections in (
            ("Xuất văn bản JSON với chữ có dấu, có cách giữ nguyên không?", ["json.dumps", "json.dump"]),
            ("Cắt dòng chữ có nhiều dấu cách và dấu phẩy thì sao?", ["str.split"]),
            ("Cắt dòng chữ đến khi gặp dấu cách đầu tiên", []),
            ("Làm sao bỏ dấu trong chuỗi tiếng Việt?", []),
            ("Đọc văn bản JSON chứa chữ có dấu", []),
        ):
            with self.subTest(question=question):
                self.assertEqual(list(section_facets(question)), sections)

    def test_multi_section_cues_require_subject_and_specific_behavior(self):
        self.assertEqual(list(section_facets("Chuỗi JSON có mã thoát Unicode hay không?")), ["json.dumps", "json.dump"])
        for question in ("Làm sao đọc văn bản JSON?", "Tìm thư mục chung của hai đường dẫn",
                         "Thêm một phần tử nhỏ nhất vào heap", "Lấy mẫu ngẫu nhiên có hoàn lại"):
            self.assertFalse(section_facets(question))

    def test_described_section_requires_one_unambiguous_operation(self):
        self.assertEqual(described_section("Xoay hàng đợi hai đầu về bên trái"), "collections.deque.rotate")
        self.assertIsNone(described_section("Thêm phần tử vào hàng đợi hai đầu"))
        self.assertIsNone(described_section("Xoay hàng đợi hai đầu rồi gom nhóm theo khóa liên tiếp"))

    def test_inferred_api_uses_named_section_with_version_filter(self):
        docs = [chunk(str(i)) for i in range(10)]
        for version in ("3.10", "3.11"):
            docs.append(api_chunk(version, "collections.deque.rotate", version))
        searcher = retriever(docs, config=dict(HYBRID_CONFIG, **{QUERY_EXPANSION_CONFIG: VI_TYPED_COMPARE}))
        for version in ("3.10", "3.11"):
            rows = searcher.search("Quay vòng hàng đợi hai đầu như thế nào?", [version], "B")
            self.assertEqual(rows[0]["chunk_id"], version)

    def test_directional_pairs_follow_clause_order_and_reject_incomplete_descriptions(self):
        pairs = (
            ("chuyển rad sang độ", "chuyển độ sang rad", "math.degrees", "math.radians"),
            ("tính giá trị sin của góc", "arcsin cho kết quả gì", "math.sin", "math.asin"),
            ("tính e mũ n", "tính log cơ số e", "math.exp", "math.log"),
            ("thành phần cuối của đường dẫn", "tên thư mục chứa nó", "os.path.basename", "os.path.dirname"),
        )
        for a, b, first, second in pairs:
            with self.subTest(first=first):
                self.assertEqual(comparison_api_pair([a, b]), [first, second])
                self.assertEqual(comparison_api_pair([b, a]), [second, first])
                self.assertEqual(comparison_api_pair([a, a]), [])
        self.assertEqual(comparison_api_pair(["thành phần cuối của danh sách", "phần thư mục"]), [])
        self.assertEqual(comparison_api_pair(["tính e mũ n", "tính log cơ số 10"]), [])

    def test_bare_bytes_operand_does_not_hide_encode_decode_pair(self):
        docs = [api_chunk("type", "bytes")]
        symbols = ("str.encode", "bytes.decode")
        for version in ("3.10", "3.11"):
            docs.extend(api_chunk(version + name, name, version) for name in symbols)
        config = dict(HYBRID_CONFIG, **{QUERY_EXPANSION_CONFIG: VI_TYPED_COMPARE})
        searcher = retriever(docs, config=config)
        encode, decode = "mã hoá văn bản sang bytes", "giải mã bytes thành chuỗi"
        for first, second, order in ((encode, decode, symbols), (decode, encode, symbols[::-1])):
            rows = searcher.search(f"Làm sao {first}, còn muốn {second} thì sao?", ["3.11"], "B")
            self.assertEqual([r["chunk_id"] for r in rows[:2]], ["3.11" + name for name in order])
        self.assertFalse(text_codec_pair([encode, "giải mã Base64 thành bytes"]))
        rows = searcher.search("bytes() nhận các đối số nào?", ["3.11"], "B")
        self.assertEqual(rows[0]["chunk_id"], "type")

    def test_alignment_uses_clause_type_then_shared_subject(self):
        question = "Căn chuỗi về trái theo độ rộng, còn căn bytearray về phải theo độ rộng?"
        for clause, signals in (
            ("căn chuỗi về trái theo độ rộng", ("left justified", "str")),
            ("căn bytearray về phải theo độ rộng", ("right justified", "bytearray")),
            ("căn về phải với cùng độ rộng", ("right justified", "str")),
            ("kiểm tra ký tự bên trái", ("", "")),
        ):
            context = "Căn chuỗi theo độ rộng" if "cùng" in clause else question
            self.assertEqual(operation_cues(clause, context), signals)

    def test_unknown_symbols_rank_by_version_eligible_definition_text(self):
        docs = [chunk(str(i)) for i in range(25)]
        for version in ("3.10", "3.11"):
            for name, phrase in (("demo.one", "largest integer"), ("demo.two", "smallest integer")):
                body = f"{name}(x)\n\nReturn the {phrase}."
                docs.append(dict(api_chunk(version + name, name, version), parent_start=0, parent_end=len(body),
                                 parent_id=version + name, text=body))
        config = dict(HYBRID_CONFIG, **{QUERY_EXPANSION_CONFIG: VI_DEFINITION_COMPARE})
        rows = retriever(docs, config=config).search(
            "Hàm nào cho số nguyên lớn nhất, còn hàm nào cho số nguyên nhỏ nhất?", ["3.11"], "B")
        self.assertEqual([row["chunk_id"] for row in rows[:2]], ["3.11demo.one", "3.11demo.two"])

    def test_two_inferred_sections_get_distinct_version_eligible_slots(self):
        question = "Muốn bỏ cụm mở đầu, còn bỏ ký tự đầu thuộc tập ký tự dùng gì?"
        docs = [chunk(str(i)) for i in range(9)]
        for version in ("3.10", "3.11"):
            docs.extend(api_chunk(version + name, name, version) for name in ("str.removeprefix", "str.lstrip"))
        searcher = retriever(docs, config=dict(HYBRID_CONFIG, **{QUERY_EXPANSION_CONFIG: VI_SECTION_COMPARE}))
        for mode in ("B", "C"):
            rows = searcher.search(question, ["3.11"], mode)
            self.assertEqual([r["chunk_id"] for r in rows[:2]], ["3.11str.removeprefix", "3.11str.lstrip"])
        self.assertEqual(comparison_clauses("Muốn so không phân biệt hoa thường. Làm thế nào?"), [])

    def test_clause_can_recover_a_passage_outside_whole_question_candidates(self):
        docs = [chunk(str(i)) for i in range(40)]
        config = dict(HYBRID_CONFIG, **{QUERY_EXPANSION_CONFIG: VI_HYBRID_CONTEXT})
        searcher = retriever(docs, [[1., 0.]] * 20 + [[0., 1.]] * 20, config)
        first, second = "Nội dung đầu tiên", "Điều gì xảy ra tiếp"
        with patch.object(searcher.embedder, "encode", side_effect=lambda texts: np.array([
                [0., 1.] if text == second else [1., 0.] for text in texts])) as encode:
            rows = searcher.search(f"{first}. {second}?", ["3.11"], "B")
        self.assertIn(second, encode.call_args.args[0])
        self.assertEqual([row["chunk_id"] for row in rows], ["0", "1", "2", "3", "4", "20"])

    def test_attaches_only_a_verified_continuation_with_room_in_context(self):
        docs = [chunk(str(i)) for i in range(6)]
        for index, start, body in ((0, 0, "A broken"), (5, 8, " sentence.")):
            docs[index].update(parent_id="section", source_sha256="hash", text=body,
                               parent_start=start, parent_end=start + len(body))
        config = dict(HYBRID_CONFIG, **{QUERY_EXPANSION_CONFIG: VI_HYBRID_CONTEXT})
        searcher = retriever(docs, config=config)
        def ids():
            return [r["chunk_id"] for r in searcher.search("Tra cứu nội dung", ["3.11"], "B")]
        self.assertEqual(ids(), ["0", "1", "2", "3", "4", "5"])
        with patch.object(searcher.embedder, "token_count", side_effect=lambda text: text.count('"chunk_id"')):
            config["context_tokens_single"] = 5
            self.assertEqual(ids(), ["0", "1", "2", "3", "4"])
        config["context_tokens_single"] = 10000
        docs[5]["source_sha256"] = "different"
        self.assertNotIn("5", ids())

    def test_translated_phrases_need_a_technical_signal(self):
        self.assertEqual(english_keyword_terms(QUESTION), ("normalization", "Unicode", "function", "string"))
        for question in ("Hàm nào tạo danh sách?", "How to normalize a Unicode string?"):
            with self.subTest(question=question):
                self.assertEqual(english_keyword_terms(question), ())

    def test_rank_fusion_rewards_agreement_and_breaks_ties_consistently(self):
        self.assertEqual(reciprocal_rank_fusion([4, 3, 7], [2, 3, 9], 4), [3, 4, 2, 7])

    def test_fallback_on_sqlite_build_without_fts5(self):
        index = KeywordIndex([chunk()])
        connection = Mock()
        connection.execute.side_effect = sqlite3.OperationalError("no such module: fts5")
        with patch("src.retrieval.keyword_index.sqlite3.connect", return_value=connection) as connect:
            self.assertEqual(index.search(("normalization",), "3.11"), [])
            self.assertEqual(index.search(("normalization",), "3.10"), [])
        connect.assert_called_once()
        connection.close.assert_called_once()

    def test_hybrid_uses_lexical_sources_within_the_target_version(self):
        try:
            with sqlite3.connect(":memory:") as probe:
                probe.execute("CREATE VIRTUAL TABLE fts_probe USING fts5(text)")
        except sqlite3.OperationalError:
            self.skipTest("SQLite không có FTS5")
        docs = [chunk(f"irrelevant{i}") for i in range(6)]
        docs.extend(dict(chunk(f"older{i}", "3.10"), text="Example\nUnicode normalization") for i in range(25))
        target = dict(api_chunk("right-version", "example.normalize"), text="Example\nUnicode normalization")
        docs.append(target)
        searcher = retriever(docs, [[1., 0.]] * (len(docs) - 1) + [[0., 1.]], HYBRID_CONFIG)
        for mode in ("B", "C"):
            evidence = searcher.search(QUESTION, ["3.11"], mode)
            self.assertIn(target["chunk_id"], {row["chunk_id"] for row in evidence})
            self.assertTrue(all(row["source_version"] == "3.11" for row in evidence))
        with patch.object(searcher.keyword_index, "search", side_effect=AssertionError("unexpected lexical lookup")):
            self.assertEqual(searcher.search("example.normalize trong Python 3.11", ["3.11"], "B")[0]["chunk_id"],
                             target["chunk_id"])
