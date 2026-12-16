import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from src.core.common import ROOT, digest, file_hash, write_json, write_jsonl
from src.retrieval.document_index import CHUNKS_PATH, META_PATH, DocumentIndex, api_sections
from src.retrieval.retrieve import lookup_sources
from src.core.runtime import index_files
from tests.fixtures import CONFIG, chunk, retriever


def api_chunk(cid, name, version="3.11"):
    item = chunk(cid, version)
    item["url"] += "#" + name
    return item


class ApiRankingTests(unittest.TestCase):
    def test_member_calls_resolve_only_for_unambiguous_constructor_bindings(self):
        docs = [api_chunk(f"counter-{i}", "collections.Counter") for i in range(6)]
        docs += [api_chunk("subtract", "collections.Counter.subtract"), api_chunk("total", "collections.Counter.total")]
        searcher = retriever(docs, config=dict(CONFIG, retrieval_ranking="api_anchor_context"))
        question = "c = collections.Counter({}); sau c.subtract({}) thì c.total() bằng bao nhiêu?"
        ids = {e["chunk_id"] for e in searcher.search(question, ["3.11"], "B")}
        self.assertTrue({"subtract", "total"} <= ids)
        ids = {e["chunk_id"] for e in searcher.search(question.replace("sau", "c = x; sau"), ["3.11"], "B")}
        self.assertFalse({"subtract", "total"} & ids)

    def setUp(self):
        docs = [chunk(f"other{i}") for i in range(6)]
        docs += [api_chunk("f1", "demo.find"), api_chunk("f2", "demo.find"),
                 api_chunk("f3", "demo.find"), api_chunk("finder", "demo.Finder.find"),
                 api_chunk("older", "demo.find", "3.10"), api_chunk("save", "demo.save")]
        self.searcher = retriever(docs, config=dict(CONFIG, retrieval_ranking="api_anchor"))

    def ids(self, question, versions=None, mode="B"):
        return [e["chunk_id"] for e in self.searcher.search(question, versions or ["3.11"], mode)]

    def test_exact_qualified_names_share_slots_and_leave_room_for_semantic_hits(self):
        self.assertEqual(self.ids("demo.find và demo.save?"),
                         ["f1", "save", "f2", "other0", "other1"])
        self.assertEqual(self.ids("Finder.find()"), ["finder", "other0", "other1", "other2", "other3"])

    def test_bare_call_requires_unique_name_and_natural_language_keeps_cosine_order(self):
        self.assertEqual(self.ids("save()")[0], "save")
        for query in ("find()", "save", "x.save()", "demo.FIND", "demo.finder", "câu hỏi bình thường"):
            with self.subTest(query=query):
                self.assertEqual(self.ids(query), [f"other{i}" for i in range(5)])

    def test_filtering_precedes_anchor_ranking_and_comparison_keeps_both_versions(self):
        self.assertEqual(self.ids("demo.find", ["3.10"]), ["older"])
        self.assertEqual(self.ids("demo.find", ["3.10", "3.11"])[:2], ["older", "f1"])
        self.assertEqual(self.ids("demo.find", ["3.10"], "A")[0], "f1")

    def test_cosine_cutoff_preserves_tie_order_after_version_filtering(self):
        documents = [chunk("other-version", "3.10"), chunk("low")]
        documents += [chunk(f"tied{i}") for i in range(6)]
        documents += [chunk("historic", history=True)]
        vectors = [[1., 0.], [0., 1.]] + [[0.6, 0.8]] * 6 + [[1., 0.]]
        searcher = retriever(documents, vectors)

        self.assertEqual([c["chunk_id"] for c in searcher.search("query", ["3.11"], "A")],
                         ["other-version", "historic", "tied0", "tied1", "tied2"])
        for mode in ("B", "C"):
            with self.subTest(mode=mode):
                self.assertEqual([c["chunk_id"] for c in searcher.search("query", ["3.11"], mode)],
                                 ["historic", "tied0", "tied1", "tied2", "tied3"])

    def test_explicit_empty_cli_query_clarifies_before_loading_or_building_index(self):
        from src.retrieval.retrieve import main

        with patch("sys.argv", ["src.retrieval.retrieve", "--query", ""]), patch("src.retrieval.embedding.SentenceEmbedder") as embedder, patch("builtins.print") as output:
            main()
        embedder.assert_not_called()
        output.assert_called_once_with("Bạn muốn hỏi nội dung gì?")

    def test_context_includes_only_the_adjacent_continuation_from_the_same_source(self):
        lead = dict(api_chunk("lead", "demo.find"), parent_id="p", parent_start=0, parent_end=15,
                    text="demo.find\nIt keeps\n")
        end = dict(lead, chunk_id="next", parent_start=15, parent_end=44, text="demo.find\nonly a reference.")
        impostor = dict(end, chunk_id="other-parent", parent_id="elsewhere")
        docs = [lead, api_chunk("definition", "demo.find")] + [chunk(f"other{i}") for i in range(5)] + [end, impostor]
        searcher = retriever(docs, config=dict(CONFIG, retrieval_ranking="api_anchor_context"))
        ids = [c["chunk_id"] for c in searcher.search("demo.find", ["3.11"], "B")]
        self.assertEqual(ids[:3], ["lead", "definition", "next"])

    def test_context_ranking_fills_slots_from_the_named_api_after_filtering(self):
        docs = [chunk(f"unrelated{i}") for i in range(5)]
        docs += [api_chunk(f"old{i}", "demo.find", "3.10") for i in range(5)]
        docs += [api_chunk(f"new{i}", "demo.find") for i in range(5)]
        searcher = retriever(docs, config=dict(CONFIG, retrieval_ranking="api_anchor_context"))
        for mode in ("B", "C"):
            with self.subTest(mode=mode):
                result = searcher.search("demo.find", ["3.10", "3.11"], mode)
                self.assertEqual([c["chunk_id"] for c in result],
                                 [cid for i in range(5) for cid in (f"old{i}", f"new{i}")])

    def test_context_resolves_unique_bare_names_and_preserves_explicit_name_priority(self):
        docs = [chunk(f"unrelated{i}") for i in range(5)]
        docs += [api_chunk("shield", "demo.shield"), api_chunk("shield_old", "demo.shield", "3.10"),
                 api_chunk("find", "demo.find"), api_chunk("finder_find", "demo.Finder.find"),
                 api_chunk("result", "demo.result")]
        searcher = retriever(docs, config=dict(CONFIG, retrieval_ranking="api_anchor_context"))
        self.assertEqual(searcher.search("shield có bị hủy?", ["3.10"], "B")[0]["chunk_id"], "shield_old")
        self.assertEqual(searcher.search("demo.shield result", ["3.11"], "B")[0]["chunk_id"], "shield")
        for query in ("find có làm được?", "unknown.shield", "shielding"):
            with self.subTest(query=query):
                self.assertEqual(searcher.search(query, ["3.11"], "B")[0]["chunk_id"], "unrelated0")


class ExactSourceLookupTests(unittest.TestCase):
    def setUp(self):
        history = dict(chunk("history", history=True), url=api_chunk("x", "demo.sample")["url"])
        docs = [api_chunk("old", "demo.sample", "3.10"), api_chunk("new", "demo.sample"), history,
                api_chunk("sample-like", "demo.sample_from"), api_chunk("find", "demo.find"),
                api_chunk("other-find", "other.find"), api_chunk("added", "demo.added")]
        self.documents = Mock(return_value=DocumentIndex(docs, {}, api_sections(docs), {}, None))
        self.retriever = Mock()
        self.retriever.return_value.search.return_value = [chunk("semantic")]

    def lookup(self, question, versions=None, mode="B"):
        return lookup_sources(question, versions or [], mode, self.retriever, get_document_index=self.documents)

    def test_exact_queries_preserve_version_and_never_fill_with_related_or_historical_sources(self):
        for question, versions, expected in (
            ("demo.sample", ["3.11"], ["new"]),
            ("Python 3.10: `demo.sample()`", [], ["old"]),
            ("sample() trong Python 3.10 và 3.11", [], ["old", "new"]),
            ("`demo.sample` in Python 3.11", [], ["new"]),
        ):
            with self.subTest(question=question):
                output = self.lookup(question, versions)
                self.assertEqual([row["chunk_id"] for row in output["evidence"]], expected)
                self.assertEqual(output["missing_versions"], [])
        self.retriever.assert_not_called()

    def test_absent_or_misspelled_qualified_api_reports_only_the_missing_versions(self):
        partial = self.lookup("demo.added", ["3.10", "3.11"])
        self.assertEqual(partial["missing_versions"], ["3.10"])
        self.assertEqual([row["chunk_id"] for row in partial["evidence"]], ["added"])
        for question in ("demo.added", "demo.ADDed", "demo.no_such_api"):
            missing = self.lookup(question, ["3.10"])
            self.assertEqual((missing["missing_versions"], missing["evidence"]), (["3.10"], []))
        self.retriever.assert_not_called()

    def test_version_validation_runs_before_loading_either_index(self):
        for question, versions, status in (("demo.sample", [], "clarify"),
                                            ("demo.sample in Python 3.11", ["3.10"], "clarify"),
                                            ("demo.sample in Python 3.12", [], "out_of_scope")):
            self.assertEqual(self.lookup(question, versions)["status"], status)
        self.documents.assert_not_called()
        self.retriever.assert_not_called()

    def test_descriptive_questions_and_unresolved_short_names_use_semantic_retrieval(self):
        for question, mode, reads_documents in (("demo.sample trong Python 3.11 đổi gì?", "B", False),
                                                 ("Python 3.11: demo.sample(population, 2)", "B", False),
                                                 ("find()", "B", True), ("tomllib", "B", True),
                                                 ("demo.sample", "A", False)):
            with self.subTest(question=question, mode=mode):
                self.documents.reset_mock()
                self.retriever.reset_mock()
                result = self.lookup(question, ["3.11"], mode)
                self.assertEqual([row["chunk_id"] for row in result["evidence"]], ["semantic"])
                self.assertEqual(self.documents.called, reads_documents)
                self.retriever.return_value.search.assert_called_once_with(question, ["3.11"], mode)

    def test_mapped_alias_prioritizes_its_focused_passage_within_each_version(self):
        docs = [api_chunk(f"part{i}", "stdlib.anchor") for i in range(7)]
        sections = api_sections(docs, {"demo.mapped": set(range(len(docs)))})
        self.documents.return_value = DocumentIndex(docs, {}, sections, {"demo.mapped": {6}}, "map")
        result = self.lookup("mapped()", ["3.11"])
        self.assertEqual([row["chunk_id"] for row in result["evidence"]], ["part6", "part0", "part1", "part2", "part3"])
        self.retriever.assert_not_called()


@unittest.skipUnless(importlib.util.find_spec("streamlit"), "Streamlit chưa được cài")
class SourceLookupUiTests(unittest.TestCase):
    def test_search_displays_local_passages_and_clears_stale_hits_after_clarification(self):
        from streamlit.testing.v1 import AppTest

        searcher = retriever([api_chunk("f1", "demo.find"), api_chunk("f2", "demo.find")])
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        with (patch("src.core.runtime.index_files", side_effect=lambda _: index_files(root)),
              patch("src.core.runtime.make_retriever", return_value=searcher) as factory,
              patch("src.core.runtime.make_pipeline") as pipeline):
            app = AppTest.from_file(str(ROOT / "app.py")).run()
            app.radio[0].set_value("Tra cứu nguồn").run()
            app.text_area[0].set_value("demo.find trong Python 3.11 hoạt động thế nào?")
            app.button[0].click().run()
            self.assertIn("Chưa có corpus/chỉ mục", app.error[0].value)
            factory.assert_not_called()
            (root / "data/corpus/index").mkdir(parents=True)
            for name in ("chunks.jsonl", "index/meta.json", "index/vectors.npy"):
                (root / "data/corpus" / name).write_bytes(b"source-lookup fixture")
            app.button[0].click().run()
            self.assertFalse(app.exception)
            self.assertEqual(len(app.expander), 2)
            self.assertIn("f1", app.expander[0].label)
            app.text_area[0].set_value("demo.find")
            app.button[0].click().run()
            self.assertFalse(app.exception)
            self.assertFalse(app.expander)
            self.assertIn("3.10 hay 3.11", app.info[0].value)
            pipeline.assert_not_called()

    def test_exact_lookup_works_without_vectors_and_marks_a_missing_version(self):
        from streamlit.testing.v1 import AppTest

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            write_jsonl(root / CHUNKS_PATH, [api_chunk("only-new", "demo.added")])
            meta = {"chunk_ids": ["only-new"], "chunks_sha256": file_hash(root / CHUNKS_PATH)}
            write_json(root / META_PATH, dict(meta, corpus_version=digest(meta)))
            with (patch("src.core.common.ROOT", root), patch("src.retrieval.cloud_corpus.cloud_corpus_enabled", return_value=False),
                  patch("src.core.runtime.make_retriever", side_effect=AssertionError("Embedding requested")) as model):
                app = AppTest.from_file(str(ROOT / "app.py")).run()
                app.radio[0].set_value("Tra cứu nguồn").run()
                app.selectbox[0].set_value("So sánh 3.10 và 3.11")
                app.text_area[0].set_value("demo.added")
                app.button[0].click().run()
                self.assertFalse(app.error or app.exception)
                self.assertIn("chỉ mục Python 3.10", app.info[0].value)
                self.assertEqual(len(app.expander), 1)
                self.assertIn("Python 3.11", app.expander[0].label)
                self.assertIn("only-new", app.expander[0].label)
                model.assert_not_called()
