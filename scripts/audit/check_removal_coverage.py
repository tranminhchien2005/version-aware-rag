"""Check current-removal coverage on frozen references, contrasts and exact replays."""
import argparse
import copy
from pathlib import Path

from scripts.audit.check_current_behavior import RecordedReply, ReplayPipeline
from scripts.evaluate.run_version_differences import CORPUS
from scripts.audit.paths import require_archive_inputs, archived_path, verify_archived_files, relocated
from src.generation import generate
from src.verification import verify
from src.core.common import ROOT, digest, file_hash, load_config, load_environment, read_json, read_jsonl, utc_now, write_json
from src.generation.llm_client import GeminiClient
from src.core.pipeline import Pipeline

DATA=ROOT/'data/benchmarks/deprecation_transfer_20261128'
CODE=['src/verification/verify.py','src/verification/claim_scope.py','src/core/pipeline.py','src/generation/generate.py','config.json','scripts/audit/check_removal_coverage.py']


def make_cases(config):
    chunks={c['chunk_id']:c for c in read_jsonl(CORPUS/'data/corpus/chunks.jsonl')}
    questions=read_jsonl(DATA/'questions.jsonl')
    pipe=Pipeline(None,None,config)
    cases=[]

    def add(case_id,group,question,versions,claims,evidence,status,labels=None,coverage=None,missing=None,b=None):
        if b is None:
            b=pipe._new(question,versions,'B',case_id)
            raw=[{k:c[k] for k in ['text','applies_to','evidence_ids']} for c in claims]
            claims=generate.validate_draft(dict(status='answer',claims=raw),evidence,versions)['claims']
            assert not verify.rule_check(claims,evidence)
            b.update(status='answer',synthetic=True,model_generation_performed=False,
                control_origin='Hand-authored source-reviewed development reference/contrast; not generated B',
                corpus_version='controlled-evidence:'+digest([c['chunk_id'] for c in evidence]),
                claims=copy.deepcopy(claims),draft_claims=copy.deepcopy(claims),evidence=copy.deepcopy(evidence),
                retrieved_ids=[c['chunk_id'] for c in evidence],answer=generate.render_answer(claims),
                citations=generate.citations_for(claims,evidence))
        cases.append(dict(case_id=case_id,group=group,b=b,expected_status=status,
            expected_labels=labels,expected_coverage=coverage,expected_missing_current_versions=missing))

    for q in questions:
        evidence=[chunks[cid] for cid in q['acceptable_evidence_sets'][0]]
        claims=[]
        for gold in q['gold_claims']:
            prefix,text=gold.split(': ',1)
            version=prefix.split()[-1]
            claims.append(dict(text=text,applies_to=[version],
                evidence_ids=[c['chunk_id'] for c in evidence if c['source_version']==version]))
        add(q['question_id'],'reference',q['question'],q['requested_versions'],claims,evidence,'answer',
            labels=['supported']*len(claims),coverage=True)
    for control in read_jsonl(DATA/'claim_controls.jsonl'):
        q=next(q for q in questions if q['question_id']=='transfer_'+control['control_id'].rsplit('_',1)[0])
        add(control['control_id'],'contrast',q['question'],control['requested_versions'],control['draft_claims'],
            [chunks[cid] for cid in control['evidence_ids']],control['expected_C_status'],
            labels=[control['expected_verdict']],coverage=True if control['expected_C_status']=='answer' else None)
    prior=read_json(ROOT/'results/experiments/runs/current_behavior_supplement_20261128/plan.json')
    for case in prior['cases']:
        b=copy.deepcopy(case['b'])
        good=case['case_id']=='warning_then_current'
        add(case['case_id'],'previous_current_behavior',b['question'],b['requested_versions'],None,None,
            case['expected_status'],labels=['supported']*len(b['draft_claims']) if good else None,
            coverage=good,missing=None if good else b['requested_versions'],b=b)
    assert len(cases)==23
    return cases


def assess(case,c):
    b=case['b']
    assert c['paired_b_run_id']==b['run_id'] and c['draft_claims']==b['draft_claims'] and c['evidence']==b['evidence']
    assert c['question']==b['question'] and c['b_draft_sha256']==digest({'claims':b['draft_claims'],'evidence':b['evidence']})
    labels=[v['label'] for v in c['verification']]
    coverage=c.get('question_coverage') or {}
    issues=[]
    if c['status']!=case['expected_status']: issues.append('Unexpected status')
    if case['expected_labels'] is not None and labels!=case['expected_labels']: issues.append('Unexpected claim labels')
    if case['expected_coverage'] is not None and coverage.get('complete')!=case['expected_coverage']: issues.append('Unexpected completeness')
    if case['expected_missing_current_versions'] is not None and (not coverage.get('rule_override') or
            set(coverage.get('missing_current_behavior_versions',[]))!=set(case['expected_missing_current_versions'])):
        issues.append('Missing-version coverage veto changed')
    call=c['llm_calls'][-1] if c['llm_calls'] else {}
    if c.get('error') or 'response' not in call or c['incremental_usage']['calls']<1 or c.get('offline_semantic_replay'):
        issues.append('No successful fresh provider verification')
    return dict(case_id=case['case_id'],group=case['group'],c_run_id=c['run_id'],status=c['status'],
        expected_status=case['expected_status'],passed=not issues,issues=issues,labels=labels,
        verification=c['verification'],question_coverage=coverage,error=c.get('error'),calls=c['incremental_usage']['calls'])


def replay_iso(config,out):
    folder=ROOT/'results/experiments/runs/iso8601_qualifiers_confirmed_20261129'
    old={c['question_id']:c for c in read_jsonl(folder/'trace.jsonl')}
    rows=[]
    for case in read_jsonl(ROOT/'data/benchmarks/iso8601_qualifier_controls_20261128/controls.jsonl'):
        pipe=ReplayPipeline(None,RecordedReply(old[case['case_id']]),config,log_path=out/'iso_replay.jsonl')
        b=copy.deepcopy(case['b']); before=digest(b)
        c=pipe.verify_b(b)
        assert digest(b)==before and c['incremental_usage']['calls']==0 and c['offline_semantic_replay']
        labels={v['claim_id']:v['label'] for v in c['verification']}
        passed=(c['status']==case['expected_C_status'] and labels==case['expected_claim_verdicts'] and
                (case['expected_coverage_complete'] is None or c['question_coverage']['complete']==case['expected_coverage_complete']))
        rows.append(dict(case_id=case['case_id'],passed=passed,status=c['status'],labels=labels,
            source_c_run_id=old[case['case_id']]['run_id'],c_run_id=c['run_id']))
    return dict(kind='exact_recorded_semantic_response_replay_not_live',provider_calls=0,checked=28,
                passed=sum(r['passed'] for r in rows),rows=rows)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args()
    require_archive_inputs(parser, "results/audits/iso8601_qualifier_fix_20261129.json",
                           "results/experiments/runs/current_behavior_supplement_20261128/plan.json",
                           "results/experiments/runs/iso8601_qualifiers_confirmed_20261129/trace.jsonl",
                           CORPUS / "data/corpus/chunks.jsonl")
    frozen=read_json(DATA/'validation.json')
    assert all(file_hash(DATA/p)==h for p,h in frozen['artifact_hashes'].items())
    protected={p:h for p,h in frozen['protected_sources'].items() if p not in ('src/verify.py', 'src/verification/verify.py')}
    sources = read_json(ROOT / 'results/audits/iso8601_qualifier_fix_20261129.json')['source_code']
    claim_scope = 'src/verification/claim_scope.py'
    protected[claim_scope] = {relocated(p): h for p, h in sources.items()}[claim_scope]
    verify_archived_files(protected)
    out=args.out.resolve()
    out.mkdir(parents=True,exist_ok=False)
    load_environment(); config=load_config(); cases=make_cases(config)
    client=GeminiClient(config); client.attempts=3
    state={p:file_hash(ROOT/p) for p in CODE}
    plan=dict(created_at=utc_now(),kind='source_bound_removal_development_controls',cases=cases,config=config,
        model_id=client.model_id,source_code=state,verifier_prompt=verify.prompt_version(),protected_sources=protected,
        data_hashes={p:file_hash(DATA/p) for p in ['validation.json','questions.jsonl','claim_controls.jsonl','question_reviews.jsonl','source_checks.jsonl']},
        human_reviewed=False,independent_benchmark=False)
    plan['plan_id']=digest(plan); write_json(out/'plan.json',plan)
    replay=replay_iso(config,out); write_json(out/'iso_replay_summary.json',replay)
    assert replay['passed']==28
    report=dict(created_at=utc_now(),plan_id=plan['plan_id'],live=True,offline_replay=False,planned=23,rows=[],
        iso_exact_replay=dict(checked=28,passed=replay['passed'],provider_calls=0),human_reviewed=False,independent_benchmark=False)
    pipe=Pipeline(None,client,config,log_path=out/'trace.jsonl')
    try:
        for case in cases:
            b=copy.deepcopy(case['b']); before=digest(b)
            c=pipe.verify_b(b)
            assert digest(b)==before
            row=assess(case,c); report['rows'].append(row)
            write_json(out/'summary.json',report)
            print(case['case_id'],c['status'],'PASS' if row['passed'] else row['issues'],flush=True)
            if c['status']=='error': break
    finally:
        pipe.close()
    report.update(completed=sum(r['status']!='error' for r in report['rows']),passed=sum(r['passed'] for r in report['rows']),
        physical_calls=sum(r['calls'] for r in report['rows']),all_passed=len(report['rows'])==23 and all(r['passed'] for r in report['rows']),
        protected_sources_unchanged=all(file_hash(archived_path(p))==h for p,h in protected.items()),
        data_unchanged=all(file_hash(DATA/p)==h for p,h in plan['data_hashes'].items()),
        code_unchanged=all(file_hash(ROOT/p)==h for p,h in state.items()))
    write_json(out/'summary.json',report)
    print({k:report[k] for k in ['completed','passed','physical_calls','all_passed','protected_sources_unchanged']})


if __name__=='__main__': main()
