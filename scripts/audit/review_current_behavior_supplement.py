"""Audit the delayed live supplement and update its report without calling an LLM."""
import argparse
from datetime import datetime, timedelta, timezone
import os
import time

from scripts.audit.paths import relocated
from src.core.common import ROOT, digest, file_hash, read_json, read_jsonl, utc_now, write_json

JOB = ROOT/'results/audits/current_behavior_supplement_job_20261128.json'
REVIEW = ROOT/'results/audits/current_behavior_supplement_review_20261128.json'
REPORT = ROOT/'results/audits/current_behavior_coverage_20261128.json'
WATCH = ROOT/'results/audits/current_behavior_supplement_review_watch_20261128.json'
EXPECTED = {'warning_then_current': 'answer', 'warning_only_both': 'insufficient_evidence'}
TERMINAL_JOB_STATUSES = ('complete', 'blocked_by_service', 'failed')


def check_case(case, row, trace):
    """Check the saved contract and provenance; not an independent semantic score."""
    b = case['b']
    errors = []
    if row['expected_status'] != EXPECTED[case['case_id']] or row['status'] != EXPECTED[case['case_id']]:
        errors.append('Unexpected final status')
    if (trace.get('mode') != 'C' or trace.get('paired_b_run_id') != b['run_id']
            or trace.get('draft_claims') != b['draft_claims'] or trace.get('evidence') != b['evidence']
            or trace.get('question') != b['question']
            or trace.get('b_draft_sha256') != digest({'claims': b['draft_claims'], 'evidence': b['evidence']})):
        errors.append('C does not preserve the planned B input')
    calls = trace.get('llm_calls', [])
    last = calls[-1] if calls else {}
    if (trace.get('offline_semantic_replay') or last.get('purpose') != 'verify' or 'response' not in last
            or 'REPLAY' in str(last.get('model_id', '')).upper()
            or last.get('requested_model_id') != b['llm_calls'][0].get('requested_model_id')
            or trace.get('incremental_usage', {}).get('calls', 0) < 1):
        errors.append('No successful fresh provider verification')
    if trace.get('status') != row['status'] or trace.get('error') or row.get('error'):
        errors.append('Inconsistent result or service error')
    coverage = trace.get('question_coverage') or {}
    if case['case_id'] == 'warning_then_current':
        verdicts = trace.get('verification', [])
        if not coverage.get('complete') or not verdicts or any(v['label'] != 'supported' for v in verdicts):
            errors.append('A valid present conclusion was not retained with supported claims')
    elif (coverage.get('complete') is not False or not coverage.get('rule_override')
          or set(coverage.get('missing_current_behavior_versions', [])) != set(b['requested_versions'])):
        errors.append('Future-only text was not identified as missing a conclusion in both versions')
    return errors


def _check_retry(plan, trace, prior):
    assert prior['row']['status'] == 'error' and prior['row']['error']['retryable']
    assert trace['verification_retry_of'] == plan['retry_of_c_run_id'] == prior['trace']['run_id']
    for key in ['system', 'payload', 'schema_sha256', 'requested_model_id']:
        assert trace['llm_calls'][-1][key] == prior['trace']['llm_calls'][-1][key]


def review_runs(job):
    """Audit every attempt, selecting a retry only after a retryable service error."""
    base = read_json(ROOT / relocated(job['out'])/'plan.json')
    assert {c['case_id'] for c in base['cases']} == set(EXPECTED) and len(base['cases']) == 2
    selected, attempts, artifacts, protected = {}, [], {}, True
    for index, run in enumerate([job['out']] + job.get('retry_runs', [])):
        folder = ROOT / relocated(run)
        plan = read_json(folder/'plan.json')
        summary = read_json(folder/'summary.json')
        traces = read_jsonl(folder/'trace.jsonl')
        assert summary['live'] and not summary['offline_replay']
        assert plan['source_code'] == job['source_code'] and plan['input_plan_sha256'] == job['input_plan_sha256']
        assert plan['verifier_prompt'] == base['verifier_prompt'] and plan['config'] == base['config']
        assert summary['plan_id'] == plan['plan_id']
        assert {c['case_id'] for c in plan['cases']} == {r['case_id'] for r in summary['rows']}
        by_run = {r['run_id']: r for r in traces}
        assert len(by_run) == len(traces) == len(summary['rows']) == len(plan['cases'])
        if index:
            assert plan['parent_plan_id'] == base['plan_id']
            for name,h in plan['prior_artifact_hashes'].items():
                assert file_hash(ROOT / relocated(plan['source_run']) / name) == h
        for case in plan['cases']:
            assert case == next(c for c in base['cases'] if c['case_id'] == case['case_id'])
            row = next(r for r in summary['rows'] if r['case_id'] == case['case_id'])
            trace = by_run[row['c_run_id']]
            assert trace['prompt_versions']['verify'] == plan['verifier_prompt']
            assert trace['incremental_usage']['calls'] == row['calls']
            if index:
                _check_retry(plan, trace, selected[case['case_id']])
            selected[case['case_id']] = dict(case=case, row=row, trace=trace, run=run)
            attempts.append(dict(case_id=case['case_id'], c_run_id=row['c_run_id'], run=run,
                                 status=row['status'], calls=row['calls'], error=row.get('error')))
        assert summary['physical_calls'] == sum(r['calls'] for r in summary['rows'])
        protected = protected and summary['protected_sources_unchanged'] and summary.get('sealed_code_unchanged', True)
        artifacts[run] = {name: {'path': (folder/name).relative_to(ROOT).as_posix(), 'sha256': file_hash(folder/name)}
                          for name in ['plan.json', 'summary.json', 'trace.jsonl']}
    rows = []
    for case_id in EXPECTED:
        item = selected[case_id]
        row, trace = item['row'], item['trace']
        errors = check_case(item['case'], row, trace)
        rows.append(dict(case_id=case_id, expected_status=EXPECTED[case_id], actual_status=row['status'],
            passed=not errors, issues=errors, c_run_id=row['c_run_id'], selected_run=item['run'],
            question_coverage=trace.get('question_coverage'), semantic_question_coverage=trace.get('semantic_question_coverage'),
            verification=trace.get('verification')))
    completed_live_cases = sum(row['actual_status'] != 'error' for row in rows)
    complete = completed_live_cases == len(rows)
    result = dict(status='reviewed' if complete else 'live_run_incomplete', rows=rows, review_complete=complete,
        completed_live_cases=completed_live_cases,
        passed=sum(row['passed'] for row in rows), all_passed=all(row['passed'] for row in rows) and protected if complete else None,
        physical_calls=sum(a['calls'] for a in attempts), attempts=attempts, artifacts=artifacts,
        source_protection_reported=protected, original_run_status=job['status'],
        review_method='Exact B, prompt, schema and sources preserved. Successful prior cases are reused; only retryable service errors may be retried.',
        limitations='Development contract review; not independent accuracy. All service errors and physical calls remain in attempt history.')
    if not protected:
        result['source_warning'] = 'Protected inputs changed during a live attempt'
    return result


def review():
    job = read_json(JOB)
    result = dict(checked_at=utc_now(), kind='automated_live_supplement_contract_review_not_independent_accuracy',
        human_reviewed=False, job_status=job['status'], scheduled_bangkok=job['run_after_bangkok'],
        expected=EXPECTED, rows=[], review_complete=False, all_passed=None, completed_live_cases=0)
    if job['status'] not in TERMINAL_JOB_STATUSES:
        result['status'] = 'awaiting_live_results'
    elif job['status'] != 'complete' and not job.get('retry_runs'):
        result.update(status='live_run_incomplete', service_result=job.get('result'), job_error=job.get('error_type'))
    else:
        result.update(review_runs(job))
    write_json(REVIEW, result)
    report = read_json(REPORT)
    # Preserve all original live/offline rows and their historical counts.
    report['supplement_review'] = result
    report['artifacts']['supplement_review'] = REVIEW.relative_to(ROOT).as_posix()
    if result['review_complete']:
        report['summary'].update(new_contrasts_awaiting_live=0, supplement_live_complete=True,
            supplement_live_passed=result['passed'], supplement_live_checked=2,
            supplement_physical_calls=result['physical_calls'],
            supplement_recorded_service_errors=sum(a['status']=='error' for a in result['attempts']))
        report['next_step'] = ('Review remaining fresh-model regression cases if needed; keep them separate from recorded-response replay.'
                               if result['all_passed'] else 'Investigate failed supplement expectations before broader regression.')
        report['supplement_resolution'] = 'Two new contrasts now have separately audited live results across preserved attempts. Original quota errors, 503 failures and offline skips remain historical records.'
    write_json(REPORT, report)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--watch', action='store_true')
    args = parser.parse_args()
    if not args.watch:
        print(review()['status']); return
    assert not WATCH.exists(), 'A review watcher receipt already exists; inspect it before starting another watcher'
    receipt = dict(started_at=utc_now(), process_id=os.getpid(), status='waiting', job=JOB.relative_to(ROOT).as_posix(),
                   review=REVIEW.relative_to(ROOT).as_posix(), provider_calls=0)
    write_json(WATCH, receipt)
    target = datetime.fromisoformat(read_json(JOB)['run_after_utc']) + timedelta(days=1)
    last_state = None
    try:
        while datetime.now(timezone.utc) < target:
            state = read_json(JOB)['status']
            if state != last_state:
                outcome = review()
                last_state = state
                if state in TERMINAL_JOB_STATUSES:
                    receipt.update(status='finished', finished_at=utc_now(), review_status=outcome['status'], all_passed=outcome['all_passed'])
                    break
            time.sleep(30)
        else:
            receipt.update(status='timed_out', finished_at=utc_now())
    except Exception as exc:
        receipt.update(status='failed', error_type=type(exc).__name__, finished_at=utc_now())
    write_json(WATCH, receipt)


if __name__ == '__main__': main()
