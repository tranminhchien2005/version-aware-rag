"""Verify frozen ISO qualifier controls with fresh Gemini calls on exact B drafts."""
import argparse
import copy
from pathlib import Path

from scripts.audit.paths import require_archive_inputs, archived_path, verify_archived_files
from src.verification import verify
from src.core.common import ROOT, digest, file_hash, load_config, load_environment, read_json, read_jsonl, utc_now, write_json
from src.generation.llm_client import GeminiClient
from src.core.pipeline import Pipeline

CONTROLS = ROOT/'data/benchmarks/iso8601_qualifier_controls_20261128'
CODE = ['src/verification/verify.py', 'src/verification/claim_scope.py', 'src/core/pipeline.py', 'src/generation/generate.py', 'config.json', 'scripts/audit/check_iso8601_qualifiers.py']


def assess(case, c):
    """Compare saved proposed labels; never present these as independent scores."""
    b = case['b']
    assert c['mode'] == 'C' and c['paired_b_run_id'] == b['run_id']
    assert c['question'] == b['question'] and c['requested_versions'] == b['requested_versions']
    assert c['draft_claims'] == b['draft_claims'] and c['evidence'] == b['evidence']
    assert c['b_draft_sha256'] == digest({'claims': b['draft_claims'], 'evidence': b['evidence']})
    actual = {v['claim_id']: v['label'] for v in c['verification']}
    issues = []
    if c['status'] != case['expected_C_status']:
        issues.append('Unexpected final status')
    if actual != case['expected_claim_verdicts']:
        issues.append('Claim labels differ from source-reviewed development expectations')
    if case['expected_coverage_complete'] is not None and (c.get('question_coverage') or {}).get('complete') != case['expected_coverage_complete']:
        issues.append('A complete qualified/narrow answer was rejected for coverage')
    call = c['llm_calls'][-1] if c['llm_calls'] else {}
    if (call.get('purpose') != 'verify' or 'response' not in call or c.get('offline_semantic_replay')
            or c['incremental_usage']['calls'] < 1 or 'REPLAY' in str(call.get('model_id', '')).upper()):
        issues.append('No successful fresh provider verification')
    if c.get('error'):
        issues.append('Service or data error; not a semantic result')
    return dict(case_id=case['case_id'], pair_id=case['pair_id'], c_run_id=c['run_id'],
        expected_status=case['expected_C_status'], status=c['status'], expected_claim_verdicts=case['expected_claim_verdicts'],
        actual_claim_verdicts=actual, expected_coverage_complete=case['expected_coverage_complete'],
        question_coverage=c.get('question_coverage'), verification=c['verification'],
        passed=not issues, issues=issues, error=c.get('error'), physical_calls=c['incremental_usage']['calls'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--resume', action='store_true', help='Continue untouched cases; retry only retryable service failures')
    args = parser.parse_args()
    require_archive_inputs(parser, "results/audits/current_behavior_supplement_review_20261128.json")
    frozen = read_json(CONTROLS/'validation.json')
    assert all(file_hash(CONTROLS/name)==h for name,h in frozen['artifact_hashes'].items())
    # The authorized verifier change is intentionally separate from frozen inputs.
    protected = {p:h for p,h in frozen['protected_sources'].items() if p not in ('src/verify.py', 'src/verification/verify.py')}
    verify_archived_files(protected)
    supplement = read_json(ROOT/'results/audits/current_behavior_supplement_review_20261128.json')
    assert supplement['review_complete'] and supplement['all_passed'], 'Finish the sealed supplement before changing C'
    cases = read_jsonl(CONTROLS/'controls.jsonl')
    assert len(cases)==28 and len({c['pair_id'] for c in cases})==14
    state = {p:file_hash(ROOT/p) for p in CODE}
    out = args.out.resolve()
    load_environment()
    config = load_config()
    client = GeminiClient(config)
    client.attempts = 3
    if args.resume:
        plan = read_json(out/'plan.json')
        assert plan['source_code']==state and plan['model_id']==client.model_id and plan['config']==config
        assert plan['controls_sha256']==file_hash(CONTROLS/'controls.jsonl')
        traces = read_jsonl(out/'trace.jsonl') if (out/'trace.jsonl').exists() else []
    else:
        out.mkdir(parents=True, exist_ok=False)
        plan = dict(created_at=utc_now(), kind='live_qualifier_development_controls_not_independent_benchmark',
            source_code=state, model_id=client.model_id, verifier_prompt=verify.prompt_version(), config=config,
            controls_path=(CONTROLS/'controls.jsonl').relative_to(ROOT).as_posix(),
            controls_sha256=file_hash(CONTROLS/'controls.jsonl'), frozen_validation_sha256=file_hash(CONTROLS/'validation.json'),
            case_ids=[c['case_id'] for c in cases], original_verifier_sha256=next(h for p, h in frozen['protected_sources'].items() if p in ('src/verify.py', 'src/verification/verify.py')),
            protected_sources=protected, maximum_provider_attempts=3, synthetic_B_inputs=True,
            live_verification=True, human_reviewed=False, independent_benchmark=False)
        plan['plan_id'] = digest(plan)
        write_json(out/'plan.json', plan)
        traces = []
    latest = {t['question_id']: t for t in traces}
    pipe = Pipeline(None, client, config, log_path=out/'trace.jsonl')

    def save():
        rows = [assess(case, latest[case['case_id']]) for case in cases if case['case_id'] in latest]
        report = dict(checked_at=utc_now(), plan_id=plan['plan_id'], live=True, offline_replay=False,
            kind='post_hoc_development_controls_not_independent_accuracy', human_reviewed=False, independent_benchmark=False,
            rows=rows, planned=28, attempted=len(rows), completed=sum(r['status']!='error' for r in rows),
            passed=sum(r['passed'] for r in rows), service_errors=sum(t['status']=='error' for t in traces),
            physical_calls=sum(t['incremental_usage']['calls'] for t in traces),
            all_passed=len(rows)==28 and all(r['passed'] for r in rows),
            expected_answer_kept=sum(r['passed'] for r in rows if r['expected_status']=='answer'),
            expected_bad_rejected=sum(r['passed'] for r in rows if r['expected_status']=='insufficient_evidence'),
            source_code=state, controls_unchanged=file_hash(CONTROLS/'controls.jsonl')==plan['controls_sha256'],
            limitations=['Hand-authored development contrasts on known examples; not independent accuracy.',
                'Synthetic marks the B input, not a simulated model response: every C outcome comes from a fresh Gemini call.',
                'A pass requires exact proposed per-claim labels as well as final status and positive-case completeness.',
                'Sources were supplied; this does not test retrieval or B generation.'])
        write_json(out/'summary.json', report)
        return report

    try:
        for case in cases:
            previous = latest.get(case['case_id'])
            if previous and previous['status'] != 'error':
                continue
            if previous and not (previous.get('error') or {}).get('retryable'):
                break
            b = copy.deepcopy(case['b']); before = digest(b)
            assert b['config']==config
            c = pipe.verify_b(b)  # Exact frozen B; no retrieval or regeneration.
            if previous:
                c['service_retry_of_control_run_id'] = previous['run_id']
            assert digest(b)==before
            traces.append(c); latest[case['case_id']] = c
            report = save()
            row = report['rows'][-1] if report['rows'][-1]['case_id']==case['case_id'] else assess(case,c)
            print(case['case_id'], c['status'], 'PASS' if row['passed'] else row['issues'], flush=True)
            if c['status']=='error':
                break
    finally:
        pipe.close()
    report = save()
    report.update(protected_sources_unchanged=all(file_hash(archived_path(p))==h for p,h in protected.items()),
                  code_unchanged_during_run=all(file_hash(ROOT/p)==h for p,h in state.items()))
    write_json(out/'summary.json', report)
    print({k:report[k] for k in ['attempted','completed','passed','physical_calls','all_passed','protected_sources_unchanged']})


if __name__ == '__main__':
    main()
