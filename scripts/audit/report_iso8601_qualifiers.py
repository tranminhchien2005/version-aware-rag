"""Audit the completed live ISO controls and record development-only results."""
import argparse
from pathlib import Path

from scripts.audit.check_iso8601_qualifiers import CONTROLS, assess
from scripts.audit.paths import require_archive_inputs, archived_path, verify_archived_files
from src.generation import generate
from src.verification import verify
from src.core.common import ROOT, digest, file_hash, read_json, read_jsonl, utc_now, write_json


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', type=Path, required=True)
    parser.add_argument('--prior-run', type=Path, action='append', default=[])
    parser.add_argument('--out', type=Path, required=True)
    args=parser.parse_args()
    require_archive_inputs(parser, "results/audits/iso8601_qualifier_tests_20261129.json")
    folder=args.run.resolve()
    plan=read_json(folder/'plan.json')
    summary=read_json(folder/'summary.json')
    controls=read_jsonl(CONTROLS/'controls.jsonl')
    traces=read_jsonl(folder/'trace.jsonl')
    by_case={t['question_id']:t for t in traces}
    assert len(traces)==len(by_case)==28
    assert summary['all_passed'] and summary['passed']==summary['completed']==28
    assert plan['plan_id']==summary['plan_id']
    verify_archived_files(plan['source_code'])
    frozen=read_json(CONTROLS/'validation.json')
    assert all(file_hash(CONTROLS/p)==h for p,h in frozen['artifact_hashes'].items())
    assert all(file_hash(archived_path(p))==h for p,h in plan['protected_sources'].items())
    assert summary['protected_sources_unchanged'] and summary['code_unchanged_during_run']
    assert plan['verifier_prompt']==verify.prompt_version()
    checks=[]; overrides=[]
    for case in controls:
        t=by_case[case['case_id']]
        row=assess(case,t)
        assert row['passed']
        call=t['llm_calls'][-1]
        units,_=verify.proposition_units(case['b']['draft_claims'])
        assert call['system']==verify.SYSTEM and call['schema_sha256']==digest(verify.SCHEMA)
        assert call['payload']==dict(question=case['b']['question'], claims=units,
            requested_versions=case['b']['requested_versions'], evidence=generate.evidence_for_prompt(case['b']['evidence']))
        assert call['requested_model_id']==plan['model_id']
        checks.append(dict(case_id=case['case_id'],c_run_id=t['run_id'],passed=True,
                           status=t['status'],claims={v['claim_id']:v['label'] for v in t['verification']}))
        for v in t['verification']:
            if v.get('scope_rule'):
                overrides.append(dict(case_id=case['case_id'],claim_id=v['claim_id'],scope_rule=v['scope_rule'],
                    semantic_label=v['semantic_verdict']['label'],final_label=v['label'],evidence_ids=v['evidence_ids']))
    for pair in read_jsonl(CONTROLS/'pairs.jsonl'):
        good,bad=[c['b'] for c in controls if c['pair_id']==pair['pair_id']]
        assert all(good[k]==bad[k] for k in ['question','requested_versions','evidence'])
    tests=read_json(ROOT/'results/audits/iso8601_qualifier_tests_20261129.json')
    assert tests['successful']
    verify_archived_files(tests['source_code'])
    prior=[]
    for path in args.prior_run:
        old=read_json(path/'summary.json')
        prior.append(dict(run=path.as_posix(),passed=old['passed'],completed=old['completed'],physical_calls=old['physical_calls'],
            failed_cases=[dict(case_id=r['case_id'],status=r['status'],issues=r['issues']) for r in old['rows'] if not r['passed']],
            artifacts={name:file_hash(path/name) for name in ['plan.json','summary.json','trace.jsonl']}))
    report=dict(checked_at=utc_now(),kind='live_iso_qualifier_development_regression',human_reviewed=False,independent_benchmark=False,
        summary=dict(pairs=14,checked=28,passed=28,qualified_or_narrow_kept=summary['expected_answer_kept'],
            overbroad_or_incorrect_rejected=summary['expected_bad_rejected'],physical_calls=summary['physical_calls'],
            scope_overrides=len(overrides),protected_sources_unchanged=True,input_controls_unchanged=True),
        implementation=['Explicit verifier instructions preserve source quantifiers, restrictions and exceptions.',
            'A narrow ISO proof check uses only ordinary, version-eligible citations belonging to the claim: exception-qualified definitions contradict universal acceptance; successful examples alone imply insufficient evidence for universal acceptance.',
            'Negation, quoted statements, explicit or relative restrictions and mixed API subjects remain with semantic verification; no extra model call is added.',
            'Direct format restrictions count as current conclusions; reported warnings and future-only statements still do not.'],
        checks=checks,scope_overrides=overrides,tests=tests,source_code=plan['source_code'],
        report_script_sha256=file_hash(ROOT/'scripts/audit/report_iso8601_qualifiers.py'),
        prior_runs=prior,total_physical_calls_all_development_runs=summary['physical_calls']+sum(r['physical_calls'] for r in prior),
        artifacts={name:dict(path=(folder/name).relative_to(ROOT).as_posix(),sha256=file_hash(folder/name))
                   for name in ['plan.json','summary.json','trace.jsonl']},
        controls_path=plan['controls_path'],controls_sha256=plan['controls_sha256'],gold_activated=False,
        limitations=['Known hand-authored development controls and source-reviewed proposed labels; not independent accuracy.',
            'Tests cover C on exact supplied B/evidence, not retrieval or new B generation.',
            'The ISO check recognizes two narrow proof patterns, not arbitrary natural-language claims, restrictions or unsupported input families.',
            'Initial unsuccessful trials remain separate; final results include deterministic scope overrides as well as fresh Gemini judgments.'],
        next_step='Fix current-behavior recognition of present removal statements in shuffle 3.11; validate against the existing deprecation transfer controls.')
    assert report['summary']['qualified_or_narrow_kept']==report['summary']['overbroad_or_incorrect_rejected']==14
    write_json(args.out,report)
    print(report['summary'])


if __name__=='__main__':
    main()
