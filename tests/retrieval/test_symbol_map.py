import copy
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from src.retrieval.chunk import build_chunks, extract_units
from src.core.common import DataError, digest, file_hash, read_json, read_jsonl, write_json
from src.retrieval.document_index import load_document_index
from src.retrieval.retrieve import Retriever, build_index
from src.retrieval.symbols import MAP_PATH, build_symbol_map, page_symbols, resolve_symbol_map
from tests.fixtures import CONFIG, FakeEmbedder, retriever
from tests.retrieval.test_api_retrieval import api_chunk


C_HTML = '''<main><section id="objects"><h1>Objects</h1>
<dl class="c function"><dt id="c.Demo_First">int Demo_First(obj)</dt><dd><p>FIRST_ONLY.</p></dd></dl>
<dl class="c function"><dt id="c.Demo_Second">int Demo_Second(obj)</dt><dd><p>SECOND_ONLY.</p></dd></dl>
</section></main>'''


def page(html, module="demo"):
    source = {"source_id": "fixture", "source_version": "3.11", "module": module,
              "sha256": digest(html), "final_url": "https://docs.python.org/3.11/library/demo.html"}
    parents = {(source["source_id"], u["anchor"]): {"parent_id": "parent-" + u["anchor"], "text": "\n\n".join(u["blocks"])}
               for u in extract_units(html, source)}
    return source, parents, page_symbols(html, source, parents)


class SymbolSpanTests(unittest.TestCase):
    def selected_text(self, entry, parents):
        by_id = {p["parent_id"]: p for p in parents.values()}
        return "\n".join(by_id[s["parent_id"]]["text"][s["start"]:s["end"]] for s in entry["spans"])

    def test_c_signature_points_to_its_own_definition_inside_the_legacy_parent(self):
        _, parents, entries = page(C_HTML)
        self.assertEqual(len(parents), 1)
        target = next(e for e in entries if e["symbol"] == "c.Demo_Second")
        text = self.selected_text(target, parents)
        self.assertIn("Demo_Second", text)
        self.assertIn("SECOND_ONLY", text)
        self.assertNotIn("FIRST_ONLY", text)

    def test_multiple_python_signatures_share_the_documented_description(self):
        html = '<main><dl class="py function"><dt id="demo.first">first()</dt><dt id="demo.alias">alias()</dt><dd><p>Shared behavior.</p></dd></dl></main>'
        _, parents, entries = page(html)
        alias = next(e for e in entries if e["symbol"] == "demo.alias")
        self.assertIn("Shared behavior", self.selected_text(alias, parents))

    def test_anchorless_constructor_requires_both_a_role_and_a_qualified_example(self):
        html = '<main><section id="constructors"><p>Use <code class="xref py py-func">create()</code> to create a value.</p><pre>demo.create()</pre></section></main>'
        _, parents, entries = page(html)
        self.assertEqual([e["symbol"] for e in entries], ["demo.create"])
        self.assertIn("create a value", self.selected_text(entries[0], parents))
        for altered in (html.replace("demo.create()", "unrelated.create()"), html.replace('class="xref py py-func"', "")):
            self.assertFalse(page(altered)[2])

    def table_page(self, proof="Widgets implement all linked operations.", href="#operations"):
        return '''<main><section id="operations"><table><tbody>
        <tr><td>s.append(x)</td><td>Appends x at the end.</td></tr>
        <tr><td>s.clear()</td><td>Removes everything.</td></tr>
        </tbody></table></section><section id="widgets"><dl class="py class"><dt id="demo.Widget">Widget()</dt><dd>
        <p>''' + proof + ' <a href="' + href + '''">Operations</a></p>
        </dd></dl></section></main>'''

    def test_inherited_table_method_includes_both_row_and_class_applicability(self):
        _, parents, entries = page(self.table_page())
        target = next(e for e in entries if e["symbol"] == "demo.Widget.append")
        text = self.selected_text(target, parents)
        self.assertIn("Appends x", text)
        self.assertIn("Widgets implement", text)
        self.assertNotIn("Removes everything", text)
        self.assertTrue(target["definition_url"].endswith("#operations"))
        self.assertFalse(target["definition_url"].endswith("#demo.Widget.append"))

    def test_reference_alone_or_a_foreign_page_does_not_establish_inheritance(self):
        for html in (self.table_page(proof="Widgets have related documentation."),
                     self.table_page(href="other.html#operations")):
            self.assertNotIn("demo.Widget.append", [e["symbol"] for e in page(html)[2]])

    def test_changed_parent_layout_cannot_silently_shift_symbol_offsets(self):
        source, parents, _ = page(C_HTML)
        next(iter(parents.values()))["text"] = "Changed parent text"
        with self.assertRaises(DataError):
            page_symbols(C_HTML, source, parents)


class SymbolMapIntegrationTests(unittest.TestCase):
    def test_low_scoring_definition_proof_survives_high_scoring_examples(self):
        docs = [api_chunk(f"example-{i}", "general-section") for i in range(6)]
        docs += [api_chunk("description", "general-section"), api_chunk("example", "general-section")]
        base = retriever(docs, [[1., 0.]] * 6 + [[0., 1.]] * 2)
        config = dict(CONFIG, retrieval_ranking="api_anchor_context")
        current = Retriever(docs, base.vectors, base.embedder, base.meta, config,
            symbol_sections={"demo.create": set(range(8))}, symbol_focus={"demo.create": {6, 7}})
        for name in ("demo.create", "create()"):
            hits = current.search(name, ["3.11"], "B")
            self.assertEqual([c["chunk_id"] for c in hits[:2]], ["description", "example"])
            self.assertEqual(len(hits), 5)

    def corpus(self, root):
        manifest = []
        for version in ("3.10", "3.11"):
            path = root / ("data/sources/raw/fixture-" + version + ".html")
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(C_HTML + "<!-- " + version + " -->", encoding="utf-8")
            manifest.append({"source_id": "fixture-" + version, "source_version": version,
                "module": "demo", "final_url": "https://docs.python.org/" + version + "/c-api/demo.html",
                "local_path": path.relative_to(root).as_posix(), "sha256": file_hash(path)})
        write_json(root / "data/corpus/manifest.json", manifest)
        write_json(root / "data/corpus/history_reviews.json", [])
        config = dict(CONFIG, retrieval_ranking="api_anchor_context")
        build_chunks(root, FakeEmbedder(), config)
        build_index(root, FakeEmbedder())
        return config

    def test_optional_map_preserves_all_index_files_and_filters_before_symbol_ranking(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            config = self.corpus(root)
            before = {name: file_hash(root / name) for name in
                      ("data/corpus/chunks.jsonl", "data/corpus/parents.jsonl", "data/corpus/index/meta.json", "data/corpus/index/vectors.npy")}
            original = Retriever.load(root, FakeEmbedder(), config)
            self.assertNotIn("Demo_Second", original.api_sections)
            data = build_symbol_map(root)
            documents = load_document_index(root)
            current = Retriever.load(root, FakeEmbedder(), config, get_document_index=lambda: documents)
            self.assertEqual({name: file_hash(root / name) for name in before}, before)
            self.assertNotEqual(original.corpus_version, current.corpus_version)
            self.assertEqual(current.symbol_map_version, data["map_version"])
            self.assertIs(current.chunks, documents.chunks)
            self.assertIs(current.api_sections, documents.api_sections)
            for version in ("3.10", "3.11"):
                hits = current.search("Demo_Second()", [version], "B")
                self.assertTrue(hits)
                self.assertTrue(all(c["source_version"] == version for c in hits))
                self.assertIn("SECOND_ONLY", " ".join(c["text"] for c in hits))

    def test_map_tampering_or_rebuilt_corpus_is_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            config = self.corpus(root)
            original = build_symbol_map(root)
            altered = copy.deepcopy(original)
            altered["entries"][0]["symbol"] = "c.Invented"
            write_json(root / MAP_PATH, altered)
            with self.assertRaises(DataError):
                Retriever.load(root, FakeEmbedder(), config)
            write_json(root / MAP_PATH, original)
            (root / "data/corpus/parents.jsonl").write_text("{}\n", encoding="utf-8")
            with self.assertRaisesRegex(DataError, "Nguồn"):
                Retriever.load(root, FakeEmbedder(), config)

    def test_even_a_rehashed_map_cannot_mix_source_versions_or_point_outside_parent(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.corpus(root)
            original = build_symbol_map(root)
            chunks = read_jsonl(root / "data/corpus/chunks.jsonl")
            index = read_json(root / "data/corpus/index/meta.json")
            for field in ("version", "offset"):
                altered = copy.deepcopy(original)
                if field == "version":
                    altered["entries"][0]["source_version"] = "3.11"
                else:
                    altered["entries"][0]["spans"][0]["end"] = 999999
                altered["map_version"] = digest({k: v for k, v in altered.items() if k != "map_version"})
                with self.assertRaises(DataError):
                    resolve_symbol_map(altered, chunks, index)

    def test_changed_html_is_rejected_before_any_map_is_published(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.corpus(root)
            (root / "data/sources/raw/fixture-3.10.html").write_text("changed", encoding="utf-8")
            with self.assertRaisesRegex(DataError, "HTML"):
                build_symbol_map(root)
            self.assertFalse((root / MAP_PATH).exists())


class SymbolMapUiTests(unittest.TestCase):
    def test_changed_map_invalidates_the_cached_retriever(self):
        import os
        from streamlit.testing.v1 import AppTest
        from src.core.common import ROOT
        from src.core.runtime import index_files

        first = retriever([api_chunk("before-map-change", "demo.find")])
        second = retriever([api_chunk("after-map-change", "demo.find")])
        without_map = retriever([api_chunk("without-map", "demo.find")])
        with tempfile.TemporaryDirectory() as temporary, patch(
                "src.core.runtime.make_retriever", side_effect=[first, second, without_map]) as factory:
            root = Path(temporary)
            (root / "data/corpus/index").mkdir(parents=True)
            for name in ("chunks.jsonl", "index/vectors.npy", "index/meta.json"):
                (root / "data/corpus" / name).write_bytes(b"index fixture")
            local_symbols = root / "data/corpus/index/api_symbols.json"
            local_symbols.write_bytes(b"before map")
            before = local_symbols.stat()
            with patch("src.core.runtime.index_files", side_effect=lambda _: index_files(root)), patch(
                    "src.core.common.load_config", return_value=dict(CONFIG, index_cache_test=str(local_symbols))):
                app = AppTest.from_file(str(ROOT / "app.py")).run()
                app.radio[0].set_value("Tra cứu nguồn").run()
                app.text_area[0].set_value("Python 3.11: demo.find trả về gì?")
                app.button[0].click().run()
                self.assertIn("before-map-change", app.expander[0].label)
                local_symbols.write_bytes(b"after! map")
                os.utime(local_symbols, ns=(before.st_atime_ns, before.st_mtime_ns))
                app.button[0].click().run()
                self.assertFalse(app.exception)
                self.assertIn("after-map-change", app.expander[0].label)
                local_symbols.unlink()
                app.button[0].click().run()
                self.assertIn("without-map", app.expander[0].label)
                local_symbols.write_bytes(b"before map")
                app.button[0].click().run()
                self.assertIn("before-map-change", app.expander[0].label)
                self.assertFalse(app.exception)
                self.assertEqual(factory.call_count, 3)


if __name__ == "__main__":
    unittest.main()
