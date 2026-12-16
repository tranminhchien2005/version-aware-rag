import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch
from zipfile import ZipFile

import numpy as np

from scripts.build.expand_corpus import ARTIFACTS, activate, archive_page, build, import_archives, snapshot_baseline
from src.retrieval.chunk import build_chunks, split_exact
from src.core.common import DataError, file_hash, read_json, read_jsonl, write_json, write_jsonl
from src.retrieval.retrieve import Retriever, build_index
from src.retrieval.symbols import MAP_PATH, build_symbol_map
from tests.fixtures import CONFIG, FakeEmbedder, chunk, retriever


class ExpansionTests(unittest.TestCase):
    def test_boundary_token_inflation_does_not_drop_text_or_abort_splitting(self):
        def count(text):
            return 5 if text == "ab " else len(text)
        pieces = split_exact("ab cdef", "", count, 4)
        self.assertEqual("".join(pieces), "ab cdef")
        self.assertTrue(all(count(piece) <= 4 for piece in pieces))

    def prepare_html(self, root, body):
        path = root / "data/sources/raw/synthetic.html"
        path.parent.mkdir(parents=True)
        path.write_text('<main><dl class="py function"><dt id="synthetic.fn">synthetic.fn()</dt><dd>' + body + '</dd></dl></main>', encoding="utf-8")
        write_json(root / "data/corpus/manifest.json", [{"source_id": "synthetic", "source_version": "3.11", "module": "synthetic",
                   "final_url": "https://docs.python.org/3.11/library/synthetic.html", "local_path": "data/sources/raw/synthetic.html", "sha256": file_hash(path)}])
        write_json(root / "data/corpus/history_reviews.json", [])

    def test_long_unreviewed_note_is_lossless_and_never_promoted_to_history(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            note = "New in version 3.11: " + "synthetic detail " * 180
            self.prepare_html(root, '<p><span class="versionmodified">New in version 3.11:</span> ' + "synthetic detail " * 180 + '</p>')
            progress = []
            rows = build_chunks(root, FakeEmbedder(), CONFIG, progress=lambda *args: progress.append(args))
            pieces = [r for r in rows if r.get("atomic_version_note") is False]
            candidate = read_jsonl(root / "data/corpus/history_candidates.jsonl")[0]
            self.assertGreater(len(pieces), 1)
            self.assertEqual("".join(r["text"].split("\n", 1)[1] for r in pieces), note.strip())
            self.assertTrue(all(r["version_note_id"] == candidate["candidate_id"] for r in pieces))
            self.assertTrue(all(r["token_count"] <= 128 and r["evidence_role"] == "ordinary" for r in rows))
            self.assertEqual(candidate["review_status"], "needs_human_review")
            self.assertEqual(progress[0][:2], (1, 1))

    def test_long_signature_keeps_exact_parent_text_with_short_embedding_prefix(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.prepare_html(root, '<p>synthetic body.</p>')
            manifest = read_json(root / "data/corpus/manifest.json")
            path = root / manifest[0]["local_path"]
            signature = "synthetic.fn(" + "long_argument, " * 130 + ")"
            path.write_text('<main><dl class="py function"><dt id="synthetic.fn">' + signature + '</dt><dd><p>Body.</p></dd></dl></main>', encoding="utf-8")
            manifest[0]["sha256"] = file_hash(path)
            write_json(root / "data/corpus/manifest.json", manifest)
            rows = build_chunks(root, FakeEmbedder(), CONFIG)
            parent = read_jsonl(root / "data/corpus/parents.jsonl")[0]
            self.assertIn(signature, parent["text"])
            self.assertTrue(all(r["section"] == signature for r in rows))
            self.assertTrue(all(r["token_count"] <= 100 for r in rows))
            self.assertEqual("".join(parent["text"][r["parent_start"]:r["parent_end"]] for r in rows), parent["text"])

    def test_batched_index_preserves_alignment_and_reports_progress(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            rows = [chunk(str(i)) for i in range(7)]
            write_jsonl(root / "data/corpus/chunks.jsonl", rows)
            write_json(root / "data/corpus/chunk_meta.json", {"embedding": FakeEmbedder.identity, "chunks_sha256": file_hash(root / "data/corpus/chunks.jsonl")})
            embedder = FakeEmbedder()
            embedder.encode = Mock(wraps=embedder.encode)
            progress = []
            meta = build_index(root, embedder, batch_size=3, progress=lambda *args: progress.append(args))
            self.assertEqual(meta["shape"], [7, 2])
            self.assertEqual([len(c.args[0]) for c in embedder.encode.call_args_list], [3, 3, 1])
            self.assertEqual(progress, [(3, 7), (6, 7), (7, 7)])
            self.assertEqual(Retriever.load(root, embedder, CONFIG).meta["chunk_ids"], [str(i) for i in range(7)])

    def test_inconsistent_batch_dimensions_fail_before_publishing_index(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            write_jsonl(root / "data/corpus/chunks.jsonl", [chunk(str(i)) for i in range(3)])
            write_json(root / "data/corpus/chunk_meta.json", {"embedding": FakeEmbedder.identity, "chunks_sha256": file_hash(root / "data/corpus/chunks.jsonl")})
            embedder = FakeEmbedder()
            embedder.encode = Mock(side_effect=[np.ones((2, 2)), np.ones((1, 3))])
            with self.assertRaises(DataError):
                build_index(root, embedder, batch_size=2)
            self.assertFalse((root / "data/corpus/index/meta.json").exists())

    def test_builtin_api_names_work_with_unqualified_and_qualified_queries(self):
        docs = [chunk("unrelated"), dict(chunk("builtin"), module="builtins", url="https://docs.python.org/3.11/library/functions.html#open"),
                dict(chunk("os-open"), module="os", url="https://docs.python.org/3.11/library/os.html#os.open")]
        index = retriever(docs, config=dict(CONFIG, retrieval_ranking="api_anchor_context"))
        for query in ("open()", "builtins.open"):
            self.assertEqual(index.search(query, ["3.11"], "B")[0]["chunk_id"], "builtin")
        self.assertEqual(index.search("os.open", ["3.11"], "B")[0]["chunk_id"], "os-open")

    def test_archive_selection_excludes_assets_old_release_notes_and_traversal(self):
        self.assertEqual(archive_page("python-3.11.18-docs-html/library/pathlib.html"), "library/pathlib.html")
        self.assertEqual(archive_page("reference/expressions.html"), "reference/expressions.html")
        for path in ("_static/app.js", "genindex.html", "whatsnew/2.7.html", "library/__pycache__/x.pyc"):
            self.assertIsNone(archive_page(path))
        for path in ("../library/os.html", "/library/os.html"):
            with self.assertRaises(DataError):
                archive_page(path)

    def test_archive_import_keeps_seed_bytes_and_filters_bad_version_pages(self):
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            seed, target = base / "seed", base / "target"
            self.prepare_html(seed, '<p>' + 'Preserved synthetic source. ' * 10 + '</p>')
            manifest = read_json(seed / "data/corpus/manifest.json")
            manifest[0]["url"] = manifest[0]["final_url"]
            write_json(seed / "data/corpus/manifest.json", manifest)
            folder = target / "archives"
            folder.mkdir(parents=True)
            with ZipFile(folder / "fixture.zip", "w") as archive:
                html = '<title>Reference — Python 3.11.18 documentation</title><main>' + 'Synthetic reference content. ' * 10 + '</main>'
                archive.writestr("reference/expressions.html", html)
                archive.writestr("library/wrong.html", html.replace("3.11.18", "3.10.22"))
            with patch("scripts.build.expand_corpus.ARCHIVES", {"3.11": "https://docs.python.org/3.11/archives/fixture.zip"}):
                result = import_archives(target, seed)
            self.assertEqual(len(result), 2)
            self.assertEqual((target / manifest[0]["local_path"]).read_bytes(), (seed / manifest[0]["local_path"]).read_bytes())
            self.assertEqual(len(read_json(target / "import.json")["excluded"]), 1)

    def test_activation_rejects_incomplete_snapshot_before_touching_active_data(self):
        with tempfile.TemporaryDirectory() as temporary:
            target = Path(temporary)
            write_json(target / "ready.json", {"files": {}})
            with patch("scripts.build.expand_corpus.ROOT", target), patch("scripts.build.expand_corpus.snapshot_baseline") as snapshot:
                with self.assertRaises(DataError):
                    activate(target, target / "baseline")
                snapshot.assert_not_called()

    def activation_fixture(self, directory):
        root, full, baseline = (Path(directory) / name for name in ("active", "full", "baseline"))
        self.prepare_html(root, "<p>Baseline documentation.</p>")
        self.prepare_html(full, "<p>Expanded documentation.</p>")
        # Distinct source bytes have distinct raw paths, as in the archive importer.
        manifest = read_json(full / "data/corpus/manifest.json")
        raw = full / manifest[0]["local_path"]
        manifest[0]["local_path"] = "data/sources/raw/expanded.html"
        raw.rename(full / manifest[0]["local_path"])
        write_json(full / "data/corpus/manifest.json", manifest)
        for folder in (root, full):
            build_chunks(folder, FakeEmbedder(), CONFIG)
            build_index(folder, FakeEmbedder())
        for name in ("data/benchmarks/dev.jsonl", "data/benchmarks/test.jsonl", "data/sources/sources.json"):
            write_json(root / name, {})
        write_json(root / "config.json", CONFIG)
        build_symbol_map(full)
        files = ["data/corpus/" + name for name in ARTIFACTS] + [MAP_PATH]
        write_json(full / "ready.json", {"files": {p: file_hash(full / p) for p in files}})
        return root, full, baseline

    def test_build_seals_the_generated_symbol_map(self):
        with tempfile.TemporaryDirectory() as directory:
            root, _, baseline = self.activation_fixture(directory)
            manifest = read_json(root / "data/corpus/manifest.json")
            manifest[0]["url"] = manifest[0]["final_url"]
            write_json(root / "data/corpus/manifest.json", manifest)
            target = Path(directory) / "built"
            with patch("scripts.build.expand_corpus.ROOT", root), patch("scripts.build.expand_corpus.ARCHIVES", {}), \
                    patch("src.retrieval.embedding.SentenceEmbedder", return_value=FakeEmbedder()):
                build(target, baseline)
                self.assertEqual(read_json(target / "ready.json")["files"][MAP_PATH], file_hash(target / MAP_PATH))
                activate(target, baseline)
                self.assertEqual(file_hash(root / MAP_PATH), file_hash(target / MAP_PATH))

    def test_activation_switches_optional_map_with_the_corpus(self):
        with tempfile.TemporaryDirectory() as directory:
            root, full, baseline = self.activation_fixture(directory)
            with patch("scripts.build.expand_corpus.ROOT", root):
                for target, expected in ((full, "Expanded"), (baseline, "Baseline"), (full, "Expanded")):
                    activate(target, baseline)
                    index = Retriever.load(root, FakeEmbedder(), CONFIG)
                    self.assertEqual((root / MAP_PATH).exists(), target == full)
                    hits = index.search("synthetic.fn", ["3.11"], "B")
                    self.assertIn(expected, " ".join(hit["text"] for hit in hits))
                saved = Path(directory) / "saved-full"
                snapshot_baseline(saved)
                self.assertEqual(read_json(saved / "baseline.json")["files"][MAP_PATH], file_hash(full / MAP_PATH))

    def test_failed_activation_restores_previous_files_and_map_presence(self):
        with tempfile.TemporaryDirectory() as directory:
            root, full, baseline = self.activation_fixture(directory)
            replace = Path.replace

            def interrupt(path, destination):
                if destination == root / "data/corpus/chunks.jsonl":
                    raise OSError("interrupted switch")
                return replace(path, destination)

            with patch("scripts.build.expand_corpus.ROOT", root):
                for target in (full, baseline):
                    paths = ["data/corpus/" + name for name in ARTIFACTS] + [MAP_PATH]
                    before = {p: file_hash(root / p) for p in paths if (root / p).is_file()}
                    with patch.object(Path, "replace", interrupt), self.assertRaisesRegex(OSError, "interrupted switch"):
                        activate(target, baseline)
                    self.assertEqual({p: file_hash(root / p) for p in paths if (root / p).is_file()}, before)
                    activate(target, baseline)

    def test_sealed_map_for_other_sources_is_rejected_before_switch(self):
        with tempfile.TemporaryDirectory() as directory:
            root, full, baseline = self.activation_fixture(directory)
            with patch("scripts.build.expand_corpus.ROOT", root):
                build_symbol_map(root)
                write_json(full / MAP_PATH, read_json(root / MAP_PATH))
                ready = read_json(full / "ready.json")
                ready["files"][MAP_PATH] = file_hash(full / MAP_PATH)
                write_json(full / "ready.json", ready)
                original = file_hash(root / "data/corpus/chunks.jsonl")
                with self.assertRaisesRegex(DataError, "Nguồn ánh xạ"):
                    activate(full, baseline)
                self.assertEqual(file_hash(root / "data/corpus/chunks.jsonl"), original)
