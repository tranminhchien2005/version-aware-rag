"""Replay exact B drafts to test per-version current-acceptance coverage."""
import argparse
import copy
from pathlib import Path

from scripts.audit.check_choice_coverage import INPUTS, cases_from
from scripts.audit.paths import require_archive_inputs, archived_path
from src.generation import generate
from src.verification import verify
from src.core.common import ROOT, digest, file_hash, load_config, load_environment, read_json, read_jsonl, utc_now, write_json
from src.core.pipeline import Pipeline
from src.core.common import empty_usage
from src.generation.llm_client import LLMReply


class RecordedReply:
    model_id = 'RECORDED_RESPONSE_REPLAY_NOT_LIVE'

    def __init__(self, source): self.source = source

    def complete(self, system, payload, schema, purpose):
        if self.source is None: raise AssertionError('No recorded semantic response')
        call = self.source['llm_calls'][-1]
        assert purpose == call['purpose'] == 'verify'
        assert system == call['system'] and payload == call['payload'] and digest(schema) == call['schema_sha256']
        return LLMReply(copy.deepcopy(call['response']), empty_usage(), self.model_id)


class ReplayPipeline(Pipeline):
    def _save(self, record):
        record.update(synthetic=True, offline_semantic_replay=True,
                      source_semantic_c_run_id=self._client.source['run_id'] if self._client.source else None)
        return super()._save(record)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--live', action='store_true')
    parser.add_argument('--offline', action='store_true', help='Replay exact saved semantic requests/responses; no provider calls')
    args = parser.parse_args()
    require_archive_inputs(parser, *INPUTS.values(), "results/experiments/deprecation_runs_20261127.jsonl",
                           "results/audits/deprecation_scope_20261127.json")
    args.out.mkdir(parents=True, exist_ok=False)
    load_environment()
    config = load_config()
    records = {key: read_jsonl(ROOT/path) for key, path in INPUTS.items()}
    previous_path = ROOT/'results/experiments/deprecation_runs_20261127.jsonl'
    previous = read_jsonl(previous_path)
    cases = []
    old = [r for r in records['versions'] if r['mode']=='B' and r['question_id'].startswith('diff_random_sample_')]
    for b in old:
        expected = 'answer' if b['requested_versions']==['3.11'] else 'insufficient_evidence'
        cases.append(dict(case_id='old_'+b['question_id'], group='old_deprecation', b=b, expected_status=expected))
    comparison = next(b for b in old if len(b['requested_versions'])==2)
    for repeat in [2,3]:
        cases.append(dict(case_id='old_compare_repeat_'+str(repeat), group='repeat_same_B', b=comparison, expected_status='insufficient_evidence'))
    current = [r for r in previous if r['mode']=='B' and r['regression_group']=='new']
    for b in current:
        cases.append(dict(case_id='correct_'+b['question_id'], group='correct_deprecation', b=b, expected_status='answer'))
    for source in previous:
        if source['regression_group']!='controls': continue
        if source['question_id'] in ['false_ban_310','false_accept_311']:
            b=copy.deepcopy(source)
            b.update(mode='B',run_id='synthetic-replay-'+source['run_id'],status='answer',synthetic=True,
                     source_c_run_id=source['run_id'],control_origin='Deliberately invalid synthetic B from saved control draft')
            b['claims']=copy.deepcopy(b['draft_claims'])
            cases.append(dict(case_id=b['question_id'], group='false_behavior', b=b, expected_status='insufficient_evidence'))
        elif source['question_id']=='future_note_only' and source['mode']=='B':
            cases.append(dict(case_id='future_note_only',group='propagated_refusal',b=source,expected_status='insufficient_evidence'))
    good = next(b for b in current if len(b['requested_versions'])==2)
    for name, texts, expected in [
        ('warning_then_current', ['Dù đã deprecated từ 3.9, nhưng hiện tại Python 3.10 vẫn nhận population là set.',
                                  'Python 3.11 bắt buộc population phải là sequence.'], 'answer'),
        ('warning_only_both', ['Python 3.10 có cảnh báo rằng trong tương lai set không còn được hỗ trợ.',
                               'Python 3.11 có cảnh báo rằng trong tương lai set không còn được hỗ trợ.'], 'insufficient_evidence')]:
        b=copy.deepcopy(good)
        b.update(run_id='synthetic-'+name,question_id=name,synthetic=True,control_origin='Explicit synthetic coverage contrast based on a saved B')
        claims=[]
        for i,(version,text) in enumerate(zip(['3.10','3.11'],texts),1):
            claims.append(dict(claim_id='c'+str(i),text=text,applies_to=[version],
                evidence_ids=[e['chunk_id'] for e in b['evidence'] if e['source_version']==version]))
        b.update(claims=copy.deepcopy(claims),draft_claims=claims,answer=generate.render_answer(claims))
        cases.append(dict(case_id=name,group='synthetic_contrast',b=b,expected_status=expected))
    for case in cases_from(records):
        cases.append(dict(case,case_id='regression_'+case['group']+'_'+case['case_id'],group='regression_32'))
    assert len(cases)==45
    protected=dict(read_json(ROOT/'results/audits/deprecation_scope_20261127.json')['protected_sources'])
    protected.update({path:file_hash(ROOT/path) for path in INPUTS.values()})
    protected[previous_path.relative_to(ROOT).as_posix()]=file_hash(previous_path)
    plan=dict(created_at=utc_now(),kind='post_hoc_current_behavior_coverage_not_independent_benchmark',human_reviewed=False,offline=args.offline,
        cases=cases,config=config,verifier_prompt=verify.prompt_version(),protected_sources=protected,
        source_code={p:file_hash(ROOT/p) for p in ['src/verification/verify.py','src/core/pipeline.py','scripts/audit/check_current_behavior.py']})
    plan['plan_id']=digest(plan)
    write_json(args.out/'plan.json',plan)
    if not args.live and not args.offline:
        print('Prepared',len(cases),'cases'); return
    if args.offline:
        pipe=ReplayPipeline(None,RecordedReply(None),config,log_path=args.out/'trace.jsonl')
    else:
        from src.generation.llm_client import GeminiClient
        pipe=Pipeline(None,lambda:GeminiClient(config),config,log_path=args.out/'trace.jsonl')
    report=dict(plan_id=plan['plan_id'],rows=[],skipped=[])
    try:
        for case in cases:
            b=case['b']; before=digest(b)
            if args.offline:
                source=next((r for r in previous if r['mode']=='C' and r['question']==b['question']
                    and r['draft_claims']==b['draft_claims'] and r['evidence']==b['evidence']
                    and r['llm_calls'] and r['llm_calls'][-1]['purpose']=='verify' and 'response' in r['llm_calls'][-1]),None)
                if source is None and b['status']=='answer' and not verify.recursion_coverage(b['question'],b['requested_versions'],b['draft_claims'],b['evidence']):
                    report['skipped'].append(dict(case_id=case['case_id'],reason='No exact recorded semantic response; needs live quota'))
                    continue
                pipe._client=RecordedReply(source)
            c=pipe.verify_b(b)
            assert digest(b)==before and c['draft_claims']==b['draft_claims'] and c['evidence']==b['evidence']
            report['rows'].append(dict(case_id=case['case_id'],group=case['group'],b_run_id=b['run_id'],c_run_id=c['run_id'],
                expected_status=case['expected_status'],status=c['status'],passed=c['status']==case['expected_status'],
                verification=c['verification'],question_coverage=c.get('question_coverage'),semantic_question_coverage=c.get('semantic_question_coverage'),
                error=c['error'],calls=c['incremental_usage']['calls']))
            write_json(args.out/'summary.json',report)
            print(case['case_id'],c['status'],flush=True)
    finally: pipe.close()
    report.update(planned_cases=len(cases),total=len(report['rows']),passed=sum(r['passed'] for r in report['rows']),physical_calls=sum(r['calls'] for r in report['rows']),
        final_errors=sum(r['status']=='error' for r in report['rows']),protected_sources_unchanged=all(file_hash(archived_path(p))==h for p,h in protected.items()))
    write_json(args.out/'summary.json',report)


if __name__=='__main__': main()
