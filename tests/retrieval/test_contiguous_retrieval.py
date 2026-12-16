import unittest

from src.verification.evidence import PassageNeighbors
from src.retrieval.query_terms import VI_CONTIGUOUS, VI_COVERAGE
from tests.fixtures import CONFIG, retriever
from tests.retrieval.test_api_retrieval import api_chunk


def span(cid, start, text, parent="demo"):
    return dict(api_chunk(cid, "demo.find"), parent_id=parent, parent_start=start,
                parent_end=start + len(text), source_sha256="a" * 64, text="prefix\n" + text)


class ContiguousRetrievalTests(unittest.TestCase):
    def test_only_split_signature_gets_immediate_detail_for_one_version(self):
        index = PassageNeighbors([span("a", 0, "f("), span("b", 2, "x)"),
                                  span("c", 4, "Return a Python object."), span("d", 0, "g()", "other")])
        links = index.detail_links([0, 3], ["python object"])
        self.assertEqual(index.order_details([0, 3], links, single_version=True), [0, 2, 3])
        self.assertEqual(index.order_details([0, 3], links, single_version=False), [0, 3, 2])
        index = PassageNeighbors([span("a", 0, "f()"), span("b", 3, "B"),
                                  span("c", 4, "Return a Python object."), span("d", 0, "g()", "other")])
        self.assertEqual(index.order_details([0, 3], links, single_version=True), [0, 3, 2])

    def test_detail_prefers_relevant_standalone_description(self):
        index = PassageNeighbors([span("a", 0, "A"), span("b", 1, "B"),
                                  span("c", 2, "Return a Python object.")])
        self.assertEqual(index.detail_links([0], ["python object"]), {2: 0})
        self.assertEqual(index.detail_links([0], ["object"]), {})
        self.assertEqual(index.detail_links([0, 2], ["python object"]), {})
        self.assertEqual(index.detail_links([0, 1], ["python object"]), {})

    def test_detail_respects_document_boundaries(self):
        for change in (dict(source_version="3.10"), dict(parent_id="other"),
                       dict(source_sha256="other"), dict(atomic_version_note=True)):
            with self.subTest(change=change):
                middle = dict(span("b", 1, "B"), **change)
                index = PassageNeighbors([span("a", 0, "A"), middle, span("c", 2, "Negative values.")])
                self.assertEqual(index.detail_links([0], ["negative"]), {})

    def test_detail_rejects_continuation_and_ties(self):
        for middle, tail, expected in [("B", "Negative values.", {2: 0}),
                                       ("B", "negative values.", {}),
                                       ("Negative", "Negative values.", {})]:
            index = PassageNeighbors([span("a", 0, "A"), span("b", 1, middle),
                                      span("c", 1 + len(middle), tail)])
            self.assertEqual(index.detail_links([0], ["negative"]), expected)

    def test_bridge_has_priority_and_is_not_duplicated(self):
        docs = [span("b", 1, "b"), span("a", 0, "a"), span("c", 2, "c"),
                span("d", 3, "important")]
        index = PassageNeighbors(docs)
        self.assertEqual(index.candidates([1, 2], ["important"]), [0, 3])
        self.assertEqual(index.candidates([0, 1, 2, 3], []), [])

    def test_only_contiguous_ordinary_spans_from_same_source(self):
        for key, value in dict(parent_start=2, source_sha256="other", source_id="different",
                               source_version="3.10", url="other", parent_id="other",
                               atomic_version_note=True, evidence_role="history_note").items():
            with self.subTest(key=key):
                second = span("b", 1, "bc")
                second[key] = value
                index = PassageNeighbors([span("a", 0, "a"), second])
                self.assertEqual(index.candidates([0], ()), [])
                self.assertEqual(index.candidates([1], ()), [])

    def test_query_match_then_split_sentence(self):
        docs = [span("a", 0, "X."), span("b", 2, "More."),
                span("c", 0, "X", "two"), span("d", 1, "continues", "two")]
        index = PassageNeighbors(docs)
        self.assertEqual(index.candidates([0, 2], []), [3, 1])
        self.assertEqual(index.candidates([0, 2], ["more"]), [1, 3])

    def test_general_guide_is_not_promoted_as_an_api(self):
        docs = [span("first", 0, "A"), span("second", 1, "b")]
        for item in docs:
            item["url"] = item["url"].split("#")[0] + "#guide-section"
        docs[1:1] = [api_chunk(str(i), f"other.item{i}") for i in range(5)]
        config = dict(CONFIG, retrieval_ranking="api_anchor_context", retrieval_query_expansion=VI_CONTIGUOUS)
        details = {}
        retriever(docs, config=config).search("What?", ["3.11"], "B", diagnostics=details)
        self.assertEqual(details["adjacent_ids"], [])

    def test_protects_top_five_and_obeys_budget(self):
        docs = [span("start", 0, "Start.")]
        docs.extend(api_chunk(str(i), f"other.item{i}") for i in range(5))
        docs.append(span("next", 6, "Next."))
        config = dict(CONFIG, retrieval_ranking="api_anchor_context", retrieval_query_expansion=VI_CONTIGUOUS)
        rt = retriever(docs, config=config)
        baseline = retriever(docs, config=dict(config, retrieval_query_expansion=VI_COVERAGE))
        for mode in ("A", "B", "C"):
            args = ("What?", ["3.11"], mode)
            details = {}
            rows = rt.search(*args, diagnostics=details)
            self.assertEqual(rows[:5], baseline.search(*args)[:5])
            self.assertEqual(details["adjacent_ids"], ["next"])
            self.assertEqual(rows[-1]["chunk_id"], "next")
            self.assertEqual(details["pre_context_ids"], [r["chunk_id"] for r in rows])
            self.assertEqual(details["context_skips"], [])
            self.assertEqual(rt.search(*args), rows)
        config["context_tokens_single"] = 1
        self.assertEqual(rt.search(*args, diagnostics=details), [])
        skips = details["context_skips"]
        self.assertEqual([s["id"] for s in skips], details["pre_context_ids"])
        self.assertEqual(skips[-1], {"id": "next", "reason": "missing_neighbor"})
        for s in skips[:-1]:
            self.assertEqual(s["reason"], "budget")
            self.assertGreater(s["trial_tokens"], details["context_limit"])
