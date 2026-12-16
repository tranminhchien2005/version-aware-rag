"""Synthetic proof patterns, never factual documentation or benchmark labels."""
import copy
import unittest

from src.verification.claim_scope import iso_answer_scope_gap, iso_scope_issue
from src.core.pipeline import Pipeline
from src.verification.verify import validate_verdicts
from tests.fixtures import CONFIG, QueueClient, chunk, retriever, verdict, verification


HEADER = 'Return a value in any valid ISO 8601 format, with the following exceptions:'
EXAMPLES = ">>> demo.parse('example')\nResult(1)\n"


def source(body=HEADER, cid='d311', version='3.11', anchor='demo.parse'):
    d = chunk(cid, version)
    d.update(text='SYNTHETIC METADATA\n'+body, parent_start=0, parent_end=len(body),
             url=d['url']+'#'+anchor)
    return d


def claim(text='demo.parse nhận mọi dạng ISO 8601 hợp lệ.', ids=None):
    return dict(claim_id='c1', text=text, applies_to=['3.11'], evidence_ids=ids or ['d311'])


class ClaimScopeTests(unittest.TestCase):
    def issue(self, text, docs=None):
        docs = docs or [source()]
        return iso_scope_issue(claim(text, [d['chunk_id'] for d in docs]), {d['chunk_id']:d for d in docs})

    def test_valid_format_does_not_silently_restore_an_omitted_exception(self):
        for text in ['demo.parse chấp nhận bất kỳ định dạng ISO 8601 hợp lệ nào.',
                     'demo.parse nhận mọi dạng ISO 8601 hợp lệ, không có ngoại lệ.',
                     'demo.parse accepts all valid ISO 8601 formats without exceptions.']:
            with self.subTest(text=text):
                self.assertEqual(self.issue(text)['label'], 'contradicted')

    def test_qualification_negation_quotes_and_narrow_inputs_remain_semantic(self):
        for text in ['demo.parse nhận mọi ISO 8601 với ngoại lệ.',
                     'demo.parse nhận mọi ISO 8601 nhưng vẫn có giới hạn.',
                     'demo.parse nhận mọi ISO 8601 trừ các dạng được nêu.',
                     'demo.parse nhận mọi ISO 8601 nếu thỏa các điều kiện này.',
                     'demo.parse không nhận mọi ISO 8601.',
                     'demo.parse does not accept all ISO 8601 formats.',
                     'Nguồn nói “nhận mọi ISO 8601” nhưng có ngoại lệ.',
                     "demo.parse nhận chuỗi 'example'.",
                     'Dấu T có thể thay bằng bất kỳ một ký tự Unicode đơn.']:
            with self.subTest(text=text):
                self.assertIsNone(self.issue(text))

    def test_only_successful_examples_constrain_a_universal_inference(self):
        for body in [EXAMPLES, '```python\n>>> from demo import parse\n'+EXAMPLES+'```\n']:
            issue = self.issue('demo.parse nhận mọi ISO 8601.', [source(body)])
            self.assertEqual(issue['label'], 'insufficient')

    def test_universal_over_a_restricted_domain_is_not_universal_over_the_standard(self):
        for text in ['demo.parse accepts all ISO 8601 formats emitted by demo.emit.',
                     'demo.parse nhận mọi định dạng ISO 8601 do demo.emit xuất ra.',
                     'demo.parse nhận mọi định dạng ISO 8601 thuộc nhóm được mô tả.',
                     'demo.parse nhận mọi ISO 8601 nhưng chỉ trong phạm vi đã nêu.']:
            with self.subTest(text=text):
                self.assertIsNone(self.issue(text))

    def test_mixed_API_subjects_are_not_assumed_to_have_identical_scope(self):
        self.assertIsNone(self.issue('demo.parse delegates to other.parse, which accepts all ISO 8601 formats.'))

    def test_error_examples_or_prose_are_not_classified_as_success_only(self):
        for body in ['Additional scope information.\n'+EXAMPLES,
                     ">>> demo.parse('bad')\nTraceback (most recent call last):\n    ...\nValueError: invalid\n",
                     ">>> demo.parse('example')\n",
                     ">>> other.parse('example')\nResult(1)\n"]:
            with self.subTest(body=body):
                self.assertIsNone(self.issue('demo.parse nhận mọi ISO 8601.', [source(body)]))

    def test_different_API_sources_are_not_used_as_counterevidence(self):
        self.assertIsNone(self.issue('other.parse nhận mọi ISO 8601.'))
        self.assertIsNone(self.issue('demo.parse nhận mọi ISO 8601.', [source(), source(cid='other',anchor='other.parse')]))

    def test_wrong_version_and_history_sources_do_not_establish_current_scope(self):
        old = source(version='3.10')
        history = source(); history['evidence_role']='history_note'
        for d in [old,history]:
            self.assertIsNone(iso_scope_issue(claim(), {'d311':d}))

    def test_metadata_is_not_current_definition_text(self):
        d=source(EXAMPLES)
        d['text']=HEADER+'\n'+d['text']
        self.assertEqual(self.issue('demo.parse nhận mọi ISO 8601.', [d])['label'], 'insufficient')

    def test_noncited_exception_header_is_not_silently_added(self):
        example=source(EXAMPLES, cid='ex')
        self.assertEqual(iso_scope_issue(claim(ids=['ex']), {'d311':source(),'ex':example})['label'],'insufficient')

    def test_unrecognized_scope_stays_with_semantic_verifier(self):
        self.assertIsNone(self.issue('demo.parse nhận mọi ISO 8601.', [source('A general description without a scope statement.')]))

    def test_contradiction_keeps_original_semantic_verdict_and_valid_proof_ids(self):
        raw=verdict()
        result=validate_verdicts({'verdicts':[raw]}, [claim()], [source()], {})[0]
        self.assertEqual(result['label'],'contradicted')
        self.assertEqual(result['semantic_verdict'],raw)
        self.assertEqual(result['evidence_ids'],['d311'])
        self.assertTrue(result['rule_override'])

    def test_examples_do_not_license_either_truth_or_falsity_of_universal(self):
        for label in ['supported','contradicted','insufficient']:
            result=validate_verdicts({'verdicts':[verdict(label=label)]}, [claim()], [source(EXAMPLES)], {})[0]
            self.assertEqual(result['label'],'insufficient')

    def test_pipeline_refuses_model_overclaim_without_changing_B_or_adding_calls(self):
        raw={k:v for k,v in claim().items() if k!='claim_id'}
        client=QueueClient([dict(status='answer',claims=[raw]),verification(verdict())])
        pipe=Pipeline(retriever([source()]),client,CONFIG)
        b=pipe.run('Python 3.11: demo.parse nhận mọi ISO 8601 không?', ['3.11'],'B')
        before=copy.deepcopy(b)
        c=pipe.verify_b(b)
        self.assertEqual(c['status'],'insufficient_evidence')
        self.assertEqual(c['verification'][0]['label'],'contradicted')
        self.assertEqual(c['verification'][0]['semantic_verdict']['label'],'supported')
        self.assertEqual(c['incremental_usage']['calls'],1)
        self.assertEqual(b,before)
        self.assertEqual(c['draft_claims'],b['draft_claims'])
        self.assertEqual(c['evidence'],b['evidence'])

    def test_scope_question_distinguishes_examples_from_a_general_conclusion(self):
        anchor = "datetime.datetime.fromisoformat"
        question = ("Python 3.11: datetime.datetime.fromisoformat có còn bị giới hạn ở định dạng do "
                    "date.isoformat hoặc datetime.isoformat xuất ra không? Nêu phạm vi hỗ trợ.")
        documents = [source(anchor=anchor),
                     source(">>> datetime.fromisoformat('20111104')\ndatetime.datetime(2011, 11, 4, 0, 0)\n",
                            cid="example", anchor=anchor),
                     source("Reduced precision dates are not currently supported.",
                            cid="exceptions", anchor=anchor)]
        examples = [claim("Chấp nhận chuỗi '20111104'.", ["example"]),
                    claim("Không nhận ngày có độ chính xác giảm.", ["exceptions"])]
        conclusion = claim("datetime.datetime.fromisoformat chấp nhận các định dạng ISO 8601 hợp lệ, có ngoại lệ.")
        for query, claims, status in (
            (question, examples, "insufficient_evidence"),
            (question, [conclusion, *examples], "answer"),
            ("Python 3.11: datetime.datetime.fromisoformat có nhận chuỗi '20111104' không?", examples[:1], "answer"),
        ):
            with self.subTest(query=query, status=status):
                raw = [{k: v for k, v in entry.items() if k != "claim_id"} for entry in claims]
                verdicts = [verdict(cid=f"c{i}", eid=entry["evidence_ids"][0])
                            for i, entry in enumerate(claims, 1)]
                client = QueueClient([dict(status="answer", claims=raw), verification(*verdicts)])
                pipe = Pipeline(retriever(documents), client, CONFIG)
                b, c = pipe.run_verified(query, ["3.11"])
                self.assertEqual(b["status"], "answer")
                self.assertEqual(c["status"], status)
                self.assertEqual(c["paired_b_run_id"], b["run_id"])
                self.assertEqual(c["evidence"], b["evidence"])
                self.assertEqual([call["purpose"] for call in client.calls], ["generate", "verify"])
                if status == "insufficient_evidence":
                    self.assertTrue(c["semantic_question_coverage"]["complete"])
                    self.assertEqual(c["question_coverage"]["missing_input_scope_versions"], ["3.11"])
                    self.assertEqual([v["label"] for v in c["verification"]], ["supported", "supported"])
                else:
                    self.assertEqual(c["claims"], b["claims"])

    def test_scope_conclusion_requires_applicable_definition_and_citation(self):
        question = "Phạm vi hỗ trợ của demo.parse trên Python 3.10 và 3.11 là gì?"
        versions = ["3.10", "3.11"]
        lead = source()
        older = source("This parser only understands strings produced by the exporter.", cid="old", version="3.10")
        unrelated = source(cid="related", anchor="demo.emit")
        older_claim = dict(claim("Chỉ nhận chuỗi từ bộ xuất.", ["old"]), applies_to=["3.10"])
        example_claim = claim("Hỗ trợ ví dụ '2011-11-04' theo chuẩn ISO 8601.")
        gap = iso_answer_scope_gap(question, versions, [older_claim, example_claim], [older, lead, unrelated])
        self.assertEqual(gap["missing_input_scope_versions"], ["3.11"])
        conclusion = claim("Các định dạng được hỗ trợ là các chuỗi ISO 8601 hợp lệ, có ngoại lệ.")
        without_definition = dict(conclusion, evidence_ids=["related"])
        self.assertEqual(
            iso_answer_scope_gap(question, versions, [older_claim, without_definition], [older, lead, unrelated]),
            gap,
        )
        self.assertIsNone(iso_answer_scope_gap(question, versions, [older_claim, conclusion], [older, lead]))
        self.assertIsNone(iso_answer_scope_gap(question, versions, [older_claim, example_claim], [older, unrelated]))
