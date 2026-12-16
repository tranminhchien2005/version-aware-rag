import importlib.util
import unittest

from src.generation.citation_continuation import citation_gap
from src.verification.verify import rule_check, validate_verdicts
from tests.fixtures import chunk, verdict


def sample():
    first = dict(chunk("a"), module="example", url="https://docs.python.org/3.11/library/example.html#example.find",
                 source_sha256="a" * 64, parent_id="p", parent_start=0, text="If the value is")
    first["parent_end"] = len(first["text"])
    second = dict(first, chunk_id="b", parent_start=first["parent_end"], text="missing, return None.")
    second["parent_end"] = second["parent_start"] + len(second["text"])
    claim = dict(claim_id="c1", text="example.find trả None nếu thiếu giá trị.",
                 applies_to=["3.11"], evidence_ids=["a", "b"])
    return claim, first, second


class CitationGapTests(unittest.TestCase):
    def test_verifier_subset_is_checked_without_adding_id(self):
        claim, first, second = sample()
        for chosen, missing in (("a", "b"), ("b", "a")):
            evidence = [second, first]
            data = {"verdicts": [verdict(eid=chosen)]}
            result, = validate_verdicts(data, [claim], evidence, rule_check([claim], evidence))
            self.assertEqual(result["label"], "insufficient")
            self.assertEqual(result["missing_evidence_ids"], [missing])
            self.assertEqual(result["evidence_ids"], [chosen])
            self.assertEqual(data["verdicts"][0]["label"], "supported")
        self.assertIsNone(citation_gap(claim, [first, second], ["a", "b"]))
        self.assertIsNone(citation_gap(claim, [first], ["a"]))

    def test_never_join_across_identity_or_gap(self):
        claim, first, second = sample()
        for k, v in dict(source_version="3.10", parent_start=99, parent_id="other",
                         source_id="other", source_sha256="other", atomic_version_note=True,
                         url=second["url"] + "more", evidence_role="history_note").items():
            with self.subTest(k=k):
                self.assertIsNone(citation_gap(claim, [first, dict(second, **{k: v})], ["a"]))

    def test_named_operation_guard(self):
        claim, first, second = sample()
        other = chunk("other")
        self.assertIsNotNone(citation_gap(claim, [first, second, other], ["other"]))
        self.assertIsNone(citation_gap(claim, [other], ["other"]))
        self.assertIsNone(citation_gap(claim, [first, dict(other, text="See example.find")], ["other"]))
        claim["text"] = "example.find khác demo.read khi không có dữ liệu."
        self.assertIsNone(citation_gap(claim, [first, second, other], ["other"]))


def render_review():
    import streamlit as st
    from src.ui.source_ui import show_claim_review
    show_claim_review(st.session_state["record"])


@unittest.skipUnless(importlib.util.find_spec("streamlit"), "Streamlit unavailable")
class ClaimReviewUiTests(unittest.TestCase):
    def display(self, **record):
        from streamlit.testing.v1 import AppTest
        app = AppTest.from_function(render_review)
        app.session_state["record"] = record
        app.run()
        self.assertFalse(app.exception)
        return app

    def test_refusal_explains_missing_chunk_without_exposing_draft(self):
        claim, first, second = sample()
        result = dict(verdict(label="insufficient", eid="a"), missing_evidence_ids=["b"])
        app = self.display(status="insufficient_evidence", mode="C", draft_claims=[claim],
                           evidence=[first, second], verification=[result])
        self.assertIn("Chưa đủ bằng chứng", app.expander[0].label)
        self.assertTrue(any("Đoạn còn thiếu" in c.value for c in app.caption))
        self.assertNotIn(claim["text"], [t.value for t in app.text])
        self.assertIn(second["text"], [t.value for t in app.text])

    def test_incomplete_coverage_and_old_history(self):
        app = self.display(mode="C", status="insufficient_evidence",
                           question_coverage=dict(complete=False, reason="Thiếu vế thứ hai"))
        self.assertTrue(app.warning)
        self.assertEqual(app.text[0].value, "Thiếu vế thứ hai")
        claim, first, _ = sample()
        app = self.display(mode="B", status="answer", claims=[claim], evidence=[None, first],
                           verification=None)
        self.assertIn("Chưa kiểm chứng", app.expander[0].label)
        self.assertTrue(any("Không tìm thấy" in c.value for c in app.caption))
        self.assertFalse(self.display(mode="C", status="error", draft_claims=[claim]).expander)
