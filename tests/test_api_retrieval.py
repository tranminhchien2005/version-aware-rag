import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from src.common import ROOT
from src.runtime import index_files
from tests.fixtures import CONFIG, chunk, retriever


def api_chunk(cid, name, version="3.11"):
    item = chunk(cid, version)
    item["url"] += "#" + name
    return item


class ApiRankingTests(unittest.TestCase):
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

    def test_explicit_empty_cli_query_clarifies_before_loading_or_building_index(self):
        from src.retrieve import main

        with patch("sys.argv", ["src.retrieve", "--query", ""]), patch("src.embedding.SentenceEmbedder") as embedder, patch("builtins.print") as output:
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


@unittest.skipUnless(importlib.util.find_spec("streamlit"), "Streamlit chưa được cài")
class SourceLookupUiTests(unittest.TestCase):
    def test_search_displays_local_passages_and_clears_stale_hits_after_clarification(self):
        from streamlit.testing.v1 import AppTest

        searcher = retriever([api_chunk("f1", "demo.find"), api_chunk("f2", "demo.find")])
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        with (patch("src.runtime.index_files", side_effect=lambda _: index_files(root)),
              patch("src.runtime.make_retriever", return_value=searcher) as factory,
              patch("src.runtime.make_pipeline") as pipeline):
            app = AppTest.from_file(str(ROOT / "app.py")).run()
            app.radio[0].set_value("Tra cứu nguồn").run()
            app.text_area[0].set_value("demo.find trong Python 3.11")
            app.button[0].click().run()
            self.assertIn("Chưa có corpus/chỉ mục", app.error[0].value)
            factory.assert_not_called()
            (root / "data/index").mkdir(parents=True)
            for name in ("chunks.jsonl", "index/meta.json", "index/vectors.npy"):
                (root / "data" / name).write_bytes(b"source-lookup fixture")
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
