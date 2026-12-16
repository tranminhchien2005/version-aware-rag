from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from streamlit.testing.v1 import AppTest

from src.compatibility.api_compare import compare_api
from src.ui.source_ui import show_version_note
from src.compatibility.api_lifecycle import DOCUMENTATION_MODE, lifecycle_question
from src.core.common import ROOT, append_jsonl, digest, file_hash, write_json, write_jsonl
from src.retrieval.document_index import CHUNKS_PATH, META_PATH, load_document_index
from src.core.history import load_history
from src.core.pipeline import Pipeline
from tests.fixtures import CONFIG, chunk, retriever


def passage(cid, version, body, start=0, anchor="demo.method"):
    row = chunk(cid, version)
    row.update(url=row["url"] + "#" + anchor, parent_id="definition", parent_start=start,
               parent_end=start + len(body), source_sha256="fixture", text="Repeated header\n" + body)
    return row


def release_passage(cid, body, start=0, anchor="removed", version="3.11"):
    return dict(passage(cid, version, body, start), parent_id="release",
                url=f"https://docs.python.org/{version}/whatsnew/{version}.html#{anchor}")


def write_document_index(root, chunks):
    write_jsonl(root / CHUNKS_PATH, chunks)
    meta = {"chunk_ids": [c["chunk_id"] for c in chunks], "chunks_sha256": file_hash(root / CHUNKS_PATH)}
    write_json(root / META_PATH, dict(meta, corpus_version=digest(meta)))


class ApiCompareTests(unittest.TestCase):
    def setUp(self):
        intro = "method(x)\n\n"
        old = intro + "Old value."
        first = intro + "New "
        extra = dict(passage("note", "3.11", "Repeated version note"), parent_start=None, parent_end=None)
        self.index = retriever([passage("old", "3.10", old), passage("end", "3.11", "value.", len(first)),
                                passage("start", "3.11", first), extra])
        self.factory = Mock(return_value=self.index)

    def test_reassembles_paragraphs_and_cites_every_piece_in_order(self):
        output = compare_api(" demo.method() ", self.factory)
        self.assertEqual(output["status"], "changed")
        self.assertEqual(output["changes"], [{"3.10": [{"text": "Old value.", "ids": ["old"]}],
                                              "3.11": [{"text": "New value.", "ids": ["start", "end"]}]}])

    def test_identical_text_with_different_chunk_boundaries(self):
        self.index.chunks[0]["text"] = self.index.chunks[0]["text"].replace("Old", "New")
        self.assertEqual(compare_api("demo.method", self.factory)["status"], "identical")

    def test_gap_prevents_comparison_and_history_cannot_supply_missing_side(self):
        self.index.chunks[1]["parent_start"] += 1
        output = compare_api("demo.method", self.factory)
        self.assertEqual((output["status"], output["changes"]), ("unaligned", []))
        self.index.chunks[0]["evidence_role"] = "history_note"
        output = compare_api("demo.method", self.factory)
        self.assertEqual((output["status"], output["sources"]["3.10"]), ("missing", []))

    def test_invalid_query_does_not_load_index(self):
        with self.assertRaises(ValueError):
            compare_api("what is new?", self.factory)
        self.factory.assert_not_called()

    def test_added_api_uses_its_own_atomic_note_even_for_a_short_query(self):
        note = dict(passage("note", "3.11", "New in version 3.11: Added demo.method method."),
                    parent_start=None, parent_end=None, atomic_version_note=True)
        index = retriever([passage("definition", "3.11", "demo.method(x)\n\nSynthetic description."), note])
        result = compare_api("method", lambda: index)
        self.assertEqual((result["status"], result["sources"]["3.10"]), ("added", []))
        self.assertEqual(result["lifecycle"], {
            "version": "3.11",
            "evidence": [{"text": "New in version 3.11: Added demo.method method.", "ids": ["note"]}],
            "urls": {"note": note["url"]},
        })

    def test_introduction_reassembles_and_cites_a_split_version_note(self):
        start = "demo.method(x)\n\nNew in version 3."
        index = retriever([passage("first", "3.11", start), passage("last", "3.11", "11.", len(start))])
        result = compare_api("demo.method", lambda: index)
        self.assertEqual(result["status"], "added")
        self.assertEqual(result["lifecycle"]["evidence"], [{"text": "New in version 3.11.", "ids": ["first", "last"]}])
        index.chunks[1]["parent_start"] += 1
        self.assertEqual(compare_api("demo.method", lambda: index)["status"], "missing")

    def test_absence_or_unrelated_note_does_not_establish_introduction(self):
        for body in ("New in version 3.10.", "New in version 3.11.1.", "New in version 3.11: Added another property.",
                     "New in version 3.11: Added demo.method.child property.",
                     '```python\ntext = """\n\nNew in version 3.11.\n\n"""\n```'):
            with self.subTest(body=body):
                index = retriever([passage("definition", "3.11", "demo.method(x)\n\n" + body)])
                self.assertEqual(compare_api("demo.method", lambda: index)["status"], "missing")
        unrelated = dict(passage("note", "3.11", "New in version 3.11."), parent_id="other-definition",
                         parent_start=None, parent_end=None, atomic_version_note=True)
        index = retriever([passage("definition", "3.11", "demo.method(x)"), unrelated])
        self.assertEqual(compare_api("demo.method", lambda: index)["status"], "missing")

    def test_removal_uses_release_notes_and_scopes_the_subject(self):
        head = "This section lists APIs removed in Python 3.11.\n\nRemoved from the demo module: The met"
        tail = ("hod() function, deprecated since Python 3.8; use demo.replacement() instead. "
                "The Namespace.old_one() and Namespace.old_two() methods, deprecated since Python 3.9.")
        old = passage("old", "3.10", "demo.method(x)")
        first = release_passage("release1", head)
        last = release_passage("release2", tail, len(head))
        index = retriever([old, last, first])
        result = compare_api("method", lambda: index)
        self.assertEqual((result["status"], result["sources"]), ("removed", {"3.10": [old], "3.11": []}))
        evidence, = result["lifecycle"]["evidence"]
        self.assertTrue(evidence["text"].startswith("Removed from the demo module: The method()"))
        self.assertEqual(evidence["ids"], ["release1", "release2"])
        self.assertEqual(result["lifecycle"]["urls"], {"release1": first["url"], "release2": last["url"]})
        self.assertEqual(compare_api("demo.Namespace.old_two", lambda: index)["status"], "removed")
        for name in ("other.method", "demo.method_extra", "demo.replacement", "old_two"):
            self.assertEqual(compare_api(name, lambda: index)["status"], "missing", name)

    def test_removed_part_future_warning_and_wrong_release_do_not_remove_the_api(self):
        old = passage("old", "3.10", "demo.method(x)\n\nDeprecated since version 3.9, will be removed in version 3.11.")
        for release in (
                release_passage("other", "Removed the x parameter of demo.method()."),
                release_passage("other", "Removed the demo.method() function's x parameter."),
                release_passage("other", "Removed demo.method() support for x."),
                release_passage("other", "```python\ntext = '''\n\nRemoved the demo.method() function.\n\n'''\n```"),
                release_passage("other", "Removed the demo.method() function.", version="3.10"),
                release_passage("other", "Removed the demo.method() function.", anchor="deprecated"),
                release_passage("other", "Removed the demo.method() function.", start=8),
        ):
            with self.subTest(release=release):
                index = retriever([old, release])
                self.assertEqual(compare_api("demo.method", lambda: index)["status"], "missing")
        new = passage("new", "3.11", "demo.method()\n\nChanged in version 3.11: Removed the parameter x.")
        index = retriever([old, new])
        self.assertEqual(compare_api("demo.method", lambda: index)["status"], "changed")

    def test_streamlit_comparison_and_replacement_of_previous_results(self):
        with patch("src.ui.api_compare_ui.compare_api",
                   side_effect=lambda name, factory: compare_api(name, self.factory)):
            app = AppTest.from_file(str(ROOT / "app.py")).run()
            app.sidebar.radio[0].set_value("So sánh API").run()
            self.factory.assert_not_called()
            app.text_input[0].input("demo.method")
            app.button[0].click().run()
            self.assertFalse(app.exception)
            self.assertEqual(len(app.columns), 2)
            self.assertIn("New value.", [t.value for t in app.text])
            self.assertTrue(any("[end]" in t.value for t in app.markdown))
            app.text_input[0].input("absent.symbol")
            app.button[0].click().run()
            self.assertTrue(any("Chưa đủ nguồn" in item.value for item in app.info))
            self.assertFalse(app.text)
            app.text_input[0].input("?")
            app.button[0].click().run()
            self.assertTrue(app.error)
            self.assertFalse(app.info)

    def test_streamlit_shows_added_and_removed_with_cited_excerpts(self):
        index = retriever([
            passage("new", "3.11", "demo.added()\n\nNew in version 3.11.", anchor="demo.added"),
            passage("old", "3.10", "demo.method(x)"),
            release_passage("release", "Removed the demo.method() function."),
        ])
        with patch("src.ui.api_compare_ui.compare_api", side_effect=lambda name, factory: compare_api(name, lambda: index)):
            app = AppTest.from_file(str(ROOT / "app.py")).run()
            app.sidebar.radio[0].set_value("So sánh API").run()
            for name, status, excerpt, reference in (
                ("demo.added", "Được thêm từ Python 3.11", "New in version 3.11.", "new"),
                ("demo.method", "Đã bị gỡ ở Python 3.11", "Removed the demo.method() function.", "release"),
            ):
                app.text_input[0].input(name)
                app.button[0].click().run()
                self.assertFalse(app.exception)
                self.assertEqual(len(app.columns), 2)
                self.assertIn(status, app.info[0].value)
                self.assertIn(excerpt, [item.value for item in app.columns[1].text])
                self.assertTrue(any(f"[{reference}]" in item.value for item in app.columns[1].markdown))

    def test_streamlit_comparison_uses_only_document_files_and_refreshes_after_a_corpus_change(self):
        for cloud in (False, True):
            with self.subTest(cloud=cloud), TemporaryDirectory() as temporary:
                root = Path(temporary)
                documents_root = root / "installed" if cloud else root
                before = passage("before", "3.11", "demo.method()\n\nNew in version 3.11.")
                after = passage("after", "3.11", "demo.method()\n\nOnly updated description.")
                write_document_index(documents_root, [before])
                with (patch("src.core.common.ROOT", root), patch("src.retrieval.cloud_corpus.cloud_corpus_enabled", return_value=cloud),
                      patch("src.retrieval.cloud_corpus.provision_cloud_corpus", return_value=documents_root) as provision,
                      patch("src.retrieval.document_index.load_document_index", wraps=load_document_index) as load_documents,
                      patch("src.core.runtime.make_retriever", side_effect=AssertionError("Vector search was requested")) as model):
                    app = AppTest.from_file(str(ROOT / "app.py")).run()
                    app.sidebar.radio[0].set_value("So sánh API").run()
                    app.text_input[0].input("?")
                    app.button[0].click().run()
                    load_documents.assert_not_called()
                    provision.assert_not_called()

                    app.text_input[0].input("demo.method")
                    for _ in range(2):
                        app.button[0].click().run()
                        self.assertFalse(app.exception)
                        self.assertIn("Được thêm", app.info[0].value)
                    load_documents.assert_called_once()
                    write_jsonl(documents_root / CHUNKS_PATH, [after])
                    app.button[0].click().run()
                    self.assertTrue(app.error)
                    self.assertFalse(app.info)

                    write_document_index(documents_root, [after])
                    app.button[0].click().run()
                    self.assertFalse(app.exception)
                    self.assertIn("Chưa đủ nguồn", app.info[0].value)
                    self.assertIn("demo.method()\n\nOnly updated description.", [item.value for item in app.text])
                    self.assertEqual(load_documents.call_count, 3)
                    self.assertEqual(provision.call_count, 4 if cloud else 0)
                    model.assert_not_called()


class LifecycleQuestionTests(unittest.TestCase):
    def test_usage_hint_needs_explicit_newer_documentation(self):
        record = dict(mode="B", status="insufficient_evidence", requested_versions=["3.10"],
                      question="Trong Python 3.10, demo.added dùng như thế nào?")
        with TemporaryDirectory() as temporary, patch("src.ui.source_ui.st") as ui:
            root = Path(temporary)
            for suffix in ("", "\n\nNew in version 3.11."):
                write_document_index(root, [passage("new", "3.11", "demo.added()" + suffix, anchor="demo.added")])
                load = Mock(return_value=load_document_index(root))
                show_version_note(record, load)
                if not suffix:
                    ui.info.assert_not_called()
            ui.info.assert_called_once()
            self.assertIn("được thêm từ Python 3.11", ui.info.call_args.args[0])
            self.assertIn("#demo.added", ui.markdown.call_args.args[0])
            load.reset_mock()
            for change in (dict(mode="C"), dict(status="answer"), dict(requested_versions=["3.11"]),
                           dict(config={"pilot_312": True}), dict(question="demo.added dùng ra sao? Và demo.old?")):
                show_version_note(dict(record, **change), load)
            load.assert_not_called()

    def test_recognizes_only_explicit_api_introduction_and_removal_questions(self):
        for question, expected in (
            ("API `demo.added()` được thêm từ bản nào?", ("demo.added", "added")),
            ("demo.added có từ phiên bản Python nào?", ("demo.added", "added")),
            ("demo.old đã bị loại bỏ ở Python nào?", ("demo.old", "removed")),
            ("In which Python version was demo.old removed?", ("demo.old", "removed")),
            ("Which Python version introduced demo.added?", ("demo.added", "added")),
            ("demo.added dùng như thế nào?", None),
            ("demo.added được thêm từ bản nào và gọi thế nào?", None),
            ("Tham số random của random.shuffle bị gỡ ở bản nào?", None),
            ("demo.added có trong Python 3.10 không?", None),
            ("demo.added bị gỡ ở Python 3.12 phải không?", None),
        ):
            with self.subTest(question=question):
                self.assertEqual(lifecycle_question(question), expected)

    def test_documents_lifecycle_answers_and_paragraph_citations_in_local_history(self):
        head = "Removed from the demo module: The old() func"
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            write_document_index(root, [
                passage("new", "3.11", "demo.added()\n\nNew in version 3.11.", anchor="demo.added"),
                passage("old", "3.10", "demo.old()", anchor="demo.old"),
                release_passage("rel1", head), release_passage("rel2", "tion, deprecated since Python 3.9.", len(head)),
            ])
            load = Mock(return_value=load_document_index(root))
            log = root / "run.jsonl"
            external = Mock(side_effect=AssertionError("Semantic retrieval or LLM was requested"))
            pipeline = Pipeline(external, external, CONFIG, log_path=log)
            question = "demo.added được thêm ở bản nào?"
            added = pipeline.run_documentation(question, [], lifecycle_question(question), load)
            self.assertEqual(added["requested_versions"], ["3.10", "3.11"])
            self.assertEqual(added["answer"], "demo.added được thêm từ Python 3.11.")
            self.assertEqual([r["chunk_id"] for r in added["citations"]], ["new"])
            question = "demo.old bị gỡ ở bản nào?"
            removed = pipeline.run_documentation(question, ["3.11"], lifecycle_question(question), load)
            self.assertEqual(removed["status"], "answer")
            self.assertEqual(removed["documentation_excerpts"], [{"text": head + "tion, deprecated since Python 3.9.",
                                                                  "ids": ["rel1", "rel2"]}])
            self.assertEqual([r["source_version"] for r in removed["citations"]], ["3.11", "3.11"])
            self.assertEqual(removed["usage"]["calls"], 0)
            self.assertFalse(removed["llm_calls"])
            wrong = pipeline.run_documentation("demo.added bị gỡ ở bản nào?", ["3.11"], ("demo.added", "removed"), load)
            self.assertEqual((wrong["status"], wrong["citations"]), ("insufficient_evidence", []))
            load.reset_mock()
            early = pipeline.run_documentation(question, ["3.10"], lifecycle_question(question), load)
            self.assertEqual(early["status"], "clarify")
            load.assert_not_called()
            external.assert_not_called()

            append_jsonl(log, dict(added, run_id="damaged", documentation_excerpts=[{"text": "bad", "ids": ["unknown"]}]))
            history = load_history(log)
            self.assertEqual(history["skipped_lines"], 1)
            self.assertEqual([entry["records"][0] for entry in history["entries"]], [early, wrong, removed, added])
            self.assertTrue(all(entry["requested_mode"] == DOCUMENTATION_MODE for entry in history["entries"]))

    def test_streamlit_routes_default_lifecycle_questions_and_reopens_them_from_history(self):
        import streamlit as st

        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            write_document_index(root, [passage("new", "3.11", "demo.method()\n\nNew in version 3.11.")])
            log = root / "run.jsonl"
            external = Mock(side_effect=AssertionError("Semantic retrieval or LLM was requested"))
            pipeline = Pipeline(external, external, CONFIG, log_path=log)
            with (patch("src.core.common.ROOT", root), patch("src.retrieval.cloud_corpus.cloud_corpus_enabled", return_value=False),
                  patch("src.core.runtime.make_pipeline", return_value=pipeline),
                  patch("src.ui.history_ui.APPLICATION_LOG", log),
                  patch("src.ui.source_ui.st.download_button", wraps=st.download_button) as download,
                  patch.object(pipeline, "run_paired", return_value=[]) as paired):
                app = AppTest.from_file(str(ROOT / "app.py")).run()
                question = "demo.method được thêm từ bản nào?"
                app.text_area[0].set_value(question)
                app.button[0].click().run()
                self.assertFalse(app.exception or app.error)
                answer = "demo.method được thêm từ Python 3.11."
                self.assertIn(answer, [item.value for item in app.text])
                self.assertIn("New in version 3.11.", [item.value for item in app.text])
                exported, markdown = [call.kwargs["data"] for call in download.call_args_list[-2:]]
                self.assertIn("New in version 3.11.", exported)
                self.assertIn("[new]", exported)
                self.assertIn("[new](<", markdown)
                self.assertEqual(app.session_state["records"][0]["mode"], DOCUMENTATION_MODE)
                paired.assert_not_called()

                app.checkbox[0].check()
                app.button[0].click().run()
                paired.assert_called_once_with(question, [])
                self.assertFalse(app.text)
                app.sidebar.radio[0].set_value("Lịch sử hỏi đáp").run()
                self.assertFalse(app.exception or app.error)
                self.assertIn(answer, [item.value for item in app.text])
                self.assertTrue(any("[new]" in item.value for item in app.markdown))
                self.assertEqual([call.kwargs["data"] for call in download.call_args_list[-2:]], [exported, markdown])
                next(b for b in app.button if b.label == "Đưa câu hỏi vào biểu mẫu").click().run()
                self.assertFalse(app.exception or app.error)
                self.assertIn(question, [item.value for item in app.text_area])
                external.assert_not_called()
