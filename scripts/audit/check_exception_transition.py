"""Fresh C verification of the saved transition case, repeats and regressions."""
import argparse
import copy
from pathlib import Path

from scripts.audit.check_iso8601_qualifiers import assess as assess_iso
from scripts.audit.check_removal_coverage import assess as assess_removal
from scripts.audit.paths import archived_path
from src.verification import verify
from src.core.common import ROOT,digest,file_hash,load_config,load_environment,read_json,read_jsonl,utc_now,write_json
from src.generation.llm_client import GeminiClient
from src.core.pipeline import Pipeline

CODE=['src/verification/verify.py','src/verification/exception_transition.py','src/verification/claim_scope.py','src/core/pipeline.py','src/generation/generate.py','config.json',
      'scripts/audit/check_exception_transition.py','scripts/audit/check_removal_coverage.py','scripts/audit/check_iso8601_qualifiers.py']
REMOVAL=ROOT/'results/experiments/runs/removal_coverage_20261129'
ISO=ROOT/'data/benchmarks/iso8601_qualifier_controls_20261128'


def cases_and_inputs():
    source=read_json(REMOVAL/'plan.json')
    cases=copy.deepcopy(source['cases'])
    target=next(c for c in cases if c['case_id']=='randrange_non_integral_311_incorrect')
    for number in [2,3]:
        repeated=copy.deepcopy(target)
        repeated.update(case_id=target['case_id']+'_repeat'+str(number),group='exact_B_transition_repeat')
        cases.append(repeated)
    for c in read_jsonl(ISO/'controls.jsonl'):
        c.update(group='iso_regression')
        cases.append(c)
    assert len(cases)==53 and len({c['case_id'] for c in cases})==53
    inputs={str(p.relative_to(ROOT).as_posix()):file_hash(p) for p in
        [REMOVAL/n for n in ['plan.json','summary.json','trace.jsonl']]+
        [ISO/n for n in ['controls.jsonl','pairs.jsonl','validation.json','questions.jsonl','question_reviews.jsonl','source_checks.jsonl']]}
    return cases,source['protected_sources'],inputs


def judge(case,c):
    if case['group']=='iso_regression':
        row=assess_iso(case,c)
        row['calls']=row.pop('physical_calls')
        row['group']=case['group']
    else:
        row=assess_removal(case,c)
    assert c['mode']=='C' and c['requested_versions']==case['b']['requested_versions']
    assert c['prompt_versions']['verify']==verify.prompt_version()
    row['exception_transition_overrides']=[v for v in c['verification'] if v.get('exception_transition_rule')]
    return row


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--resume',action='store_true')
    args=parser.parse_args(); out=args.out.resolve()
    load_environment(); config=load_config()
    cases,protected,inputs=cases_and_inputs()
    assert all(file_hash(archived_path(p))==h for p,h in protected.items())
    state={p:file_hash(ROOT/p) for p in CODE}
    client=GeminiClient(config); client.attempts=3
    if args.resume:
        plan=read_json(out/'plan.json'); previous=read_json(out/'summary.json')
        assert plan['source_code']==state and plan['input_hashes']==inputs
        assert plan['model_id']==client.model_id and plan['config']==config
        cases=plan['cases']; rows=previous['rows']; attempts=previous['attempts']
    else:
        out.mkdir(parents=True,exist_ok=False)
        plan=dict(created_at=utc_now(),kind='live_exception_transition_development_regression',cases=cases,
            source_code=state,config=config,model_id=client.model_id,verifier_prompt=verify.prompt_version(),
            protected_sources=protected,input_hashes=inputs,human_reviewed=False,independent_benchmark=False,
            note='All B records/evidence are preserved, including two exact-B repeats; every C response is fresh, not replayed.')
        plan['plan_id']=digest(plan); write_json(out/'plan.json',plan)
        rows=[]; attempts=[]
    latest={r['case_id']:r for r in rows}
    pipe=Pipeline(None,client,config,log_path=out/'trace.jsonl')

    def save():
        current=[latest[c['case_id']] for c in cases if c['case_id'] in latest]
        summary=dict(checked_at=utc_now(),plan_id=plan['plan_id'],live=True,offline_replay=False,
            human_reviewed=False,independent_benchmark=False,planned=53,rows=current,attempts=attempts,
            completed=sum(r['status']!='error' for r in current),passed=sum(r['passed'] for r in current),
            all_passed=len(current)==53 and all(r['passed'] for r in current),physical_calls=sum(r['calls'] for r in attempts))
        write_json(out/'summary.json',summary)
        return summary

    try:
        for case in cases:
            prior=latest.get(case['case_id'])
            if prior and prior['status']!='error': continue
            if prior and not (prior.get('error') or {}).get('retryable'): break
            b=copy.deepcopy(case['b']); before=digest(b)
            c=pipe.verify_b(b)
            assert digest(b)==before
            row=judge(case,c)
            latest[case['case_id']]=row
            attempts.append(dict(case_id=case['case_id'],c_run_id=c['run_id'],status=c['status'],
                calls=c['incremental_usage']['calls'],retry_of_c_run_id=prior['c_run_id'] if prior else None,error=c.get('error')))
            save()
            print(case['case_id'],c['status'],'PASS' if row['passed'] else row['issues'],flush=True)
            if c['status']=='error': break
    finally:
        pipe.close()
    summary=save()
    summary.update(protected_sources_unchanged=all(file_hash(archived_path(p))==h for p,h in protected.items()),
        inputs_unchanged=all(file_hash(ROOT/p)==h for p,h in inputs.items()),
        code_unchanged=all(file_hash(ROOT/p)==h for p,h in state.items()))
    write_json(out/'summary.json',summary)
    print({k:summary[k] for k in ['completed','passed','physical_calls','all_passed','protected_sources_unchanged']})


if __name__=='__main__': main()
