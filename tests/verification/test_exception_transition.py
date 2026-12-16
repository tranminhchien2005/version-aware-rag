"""Synthetic transition assertions, not factual Python/API documentation."""
import copy
import unittest

from src.verification.exception_transition import future_exception_issue
from src.core.pipeline import Pipeline
from src.verification.verify import validate_verdicts
from tests.fixtures import CONFIG,QueueClient,chunk,retriever,verdict,verification


BODY="Deprecated since version 3.10: The exception raised for non-integral values such as demo.parse(2.5) or demo.parse('2') will be changed from ValueError to TypeError ."
TEXT="demo.parse(2.5) và demo.parse('2') hiện đều gây TypeError vì đã deprecated từ 3.10."


def source(body=BODY,cid='d311',version='3.11',anchor='demo.parse'):
    d=chunk(cid,version)
    d.update(text='SYNTHETIC HEADER\n'+body,parent_start=0,parent_end=len(body),url=d['url']+'#'+anchor)
    return d


def claim(text=TEXT,ids=None):
    return dict(claim_id='c1',text=text,applies_to=['3.11'],evidence_ids=ids or ['d311'])


class ExceptionTransitionTests(unittest.TestCase):
    def issue(self,text=TEXT,body=BODY,doc=None):
        return future_exception_issue(claim(text),{'d311':doc or source(body)})

    def test_explicit_old_to_new_transition_refutes_current_new_exception(self):
        result=self.issue()
        self.assertEqual(result['label'],'contradicted')
        self.assertEqual(result['evidence_ids'],['d311'])
        self.assertEqual(result['exception_transitions'][0]['current_exception'],'ValueError')
        self.assertEqual(result['exception_transitions'][0]['future_exception'],'TypeError')

    def test_single_literal_input_and_equivalent_numeric_spelling_are_allowed(self):
        for text in ['demo.parse(2.50) hiện gây TypeError.',"parse('2') currently raises TypeError."]:
            with self.subTest(text=text):
                self.assertEqual(self.issue(text)['label'],'contradicted')

    def test_other_inputs_and_other_API_are_not_covered(self):
        for text in ['demo.parse(2.0) hiện gây TypeError.', 'other.parse(2.5) hiện gây TypeError.',
                     'demo.parse(2+0.5) hiện gây TypeError.', 'demo.parse(value=2.5) hiện gây TypeError.']:
            with self.subTest(text=text):
                self.assertIsNone(self.issue(text))

    def test_negation_future_quotes_and_uncertainty_do_not_assert_current_new_type(self):
        for text in ['demo.parse(2.5) hiện không gây TypeError.', 'demo.parse(2.5) sẽ gây TypeError.',
                     'Nếu demo.parse(2.5) hiện gây TypeError thì cần sửa.',
                     'Không rõ demo.parse(2.5) hiện gây TypeError hay không.',
                     '“demo.parse(2.5) hiện gây TypeError.”',
                     'demo.parse(2.5) hiện gây TypeError nếu bật tùy chọn khác.']:
            with self.subTest(text=text):
                self.assertIsNone(self.issue(text))

    def test_current_old_type_is_not_automatically_promoted_to_supported(self):
        self.assertIsNone(self.issue(TEXT.replace('TypeError','ValueError')))

    def test_future_only_warning_and_bare_deprecation_do_not_identify_old_type(self):
        for body in ['Deprecated since version 3.10: In the future, demo.parse(2.5) will raise TypeError.',
                     'Deprecated since version 3.10: This behavior is deprecated.',
                     BODY.replace('will be changed from ValueError to TypeError','will raise TypeError')]:
            with self.subTest(body=body):
                self.assertIsNone(self.issue(body=body))

    def test_conditional_or_future_old_state_is_not_taken_as_current(self):
        for body in [BODY.replace('non-integral values','future values'),
                     BODY.replace('non-integral values','values after migration'),
                     'In a future release, '+BODY,
                     BODY.replace('will be changed','might be changed')]:
            with self.subTest(body=body):
                self.assertIsNone(self.issue(body=body))

    def test_wrong_version_and_history_metadata_do_not_supply_current_type(self):
        for field,value in [('source_version','3.10'),('evidence_role','history_note')]:
            d=source(); d[field]=value
            self.assertIsNone(self.issue(doc=d))

    def test_noncited_transition_and_mixed_sources_do_not_force_a_label(self):
        prose=source('A different current behavior.',cid='other')
        self.assertIsNone(future_exception_issue(claim(ids=['other']),{'d311':source(),'other':prose}))
        self.assertIsNone(future_exception_issue(claim(ids=['d311','other']),{'d311':source(),'other':prose}))

    def test_unknown_exception_types_and_subclasses_do_not_imply_contradiction(self):
        for old,new in [('CustomValueError','CustomTypeError'),('UnicodeError','ValueError')]:
            body=BODY.replace('ValueError to TypeError',old+' to '+new)
            self.assertIsNone(self.issue(text=TEXT.replace('TypeError',new),body=body))

    def test_transition_is_read_from_body_not_repeated_metadata(self):
        d=source('An ordinary paragraph.')
        d['text']=BODY+'\n'+d['text']
        self.assertIsNone(self.issue(doc=d))

    def test_incorrect_model_labels_are_corrected_with_original_judgment_retained(self):
        for label in ['supported','insufficient']:
            raw=verdict(label=label)
            result=validate_verdicts({'verdicts':[raw]},[claim()],[source()],{})[0]
            self.assertEqual(result['label'],'contradicted')
            self.assertEqual(result['semantic_verdict'],raw)
            self.assertTrue(result['rule_override'])

    def test_pipeline_reuses_exact_B_and_a_single_verifier_call(self):
        raw={k:v for k,v in claim().items() if k!='claim_id'}
        client=QueueClient([dict(status='answer',claims=[raw]),verification(verdict(label='insufficient'))])
        pipe=Pipeline(retriever([source()]),client,CONFIG)
        b=pipe.run('Python 3.11: demo.parse(2.5) gây ngoại lệ gì?', ['3.11'],'B')
        before=copy.deepcopy(b); c=pipe.verify_b(b)
        self.assertEqual(c['status'],'insufficient_evidence')
        self.assertEqual(c['verification'][0]['label'],'contradicted')
        self.assertEqual(c['verification'][0]['semantic_verdict']['label'],'insufficient')
        self.assertEqual(c['incremental_usage']['calls'],1)
        self.assertEqual(b,before)
        self.assertEqual(c['draft_claims'],b['draft_claims'])
        self.assertEqual(c['evidence'],b['evidence'])
