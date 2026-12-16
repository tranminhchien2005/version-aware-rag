"""Run only the two pending live contrasts, optionally after a recorded quota reset."""
import argparse
import copy
from datetime import datetime, timedelta, timezone
from pathlib import Path
import re
import time

from scripts.audit.paths import archived_path, relocated
from src.core.common import ROOT, digest, file_hash, load_config, load_environment, read_json, utc_now, write_json
from src.verification import verify
from src.core.pipeline import Pipeline

PENDING = {'warning_then_current', 'warning_only_both'}
INPUT = ROOT/'results/experiments/runs/current_behavior_offline_checked_20261128/plan.json'
CODE = ['src/verification/verify.py', 'src/core/pipeline.py', 'src/generation/generate.py', 'config.json', 'scripts/evaluate/supplement_current_behavior.py']


def run(out, sealed=None):
    from src.generation.llm_client import GeminiClient
    load_environment()
    source = read_json(INPUT)
    cases = [c for c in source['cases'] if c['case_id'] in PENDING]
    assert len(cases) == 2 and {c['case_id'] for c in cases} == PENDING
    assert source['verifier_prompt'] == verify.prompt_version()
    config = load_config()
    assert config == source['config']
    state = {p:file_hash(ROOT/p) for p in CODE}
    if sealed is not None:
        expected = {relocated(p): h for p, h in sealed['source_code'].items()}
        if state != expected or file_hash(INPUT) != sealed['input_plan_sha256']:
            raise ValueError('Source or input plan changed while waiting')
    out.mkdir(parents=True, exist_ok=False)
    plan = dict(created_at=utc_now(), kind='two_pending_live_contrasts_not_independent_benchmark', cases=cases,
                input_plan_sha256=file_hash(INPUT), source_code=state, verifier_prompt=verify.prompt_version(), config=config)
    plan['plan_id'] = digest(plan)
    write_json(out/'plan.json', plan)
    client = GeminiClient(config)
    assert all(c['b']['llm_calls'][0].get('requested_model_id') == client.model_id for c in cases), 'Model differs from the saved B drafts'
    client.attempts = 1  # One call is enough to discover exhausted daily quota.
    pipe = Pipeline(None, client, config, log_path=out/'trace.jsonl')
    report = dict(created_at=utc_now(), plan_id=plan['plan_id'], model_id=client.model_id, rows=[], planned_cases=2, live=True, offline_replay=False)
    try:
        for case in cases:
            b = copy.deepcopy(case['b']); before = digest(b)
            c = pipe.verify_b(b)
            assert digest(b) == before and c['draft_claims'] == b['draft_claims'] and c['evidence'] == b['evidence']
            report['rows'].append(dict(case_id=case['case_id'], b_run_id=b['run_id'], c_run_id=c['run_id'],
                expected_status=case['expected_status'], status=c['status'], passed=c['status']==case['expected_status'],
                verification=c['verification'], question_coverage=c.get('question_coverage'),
                semantic_question_coverage=c.get('semantic_question_coverage'), error=c['error'], calls=c['incremental_usage']['calls']))
            write_json(out/'summary.json', report)
            print(case['case_id'], c['status'], flush=True)
            if c['status'] == 'error':
                error = c['error'] or {}
                if error.get('code') == 429:
                    # Gemini's daily-quota response includes a duration such as
                    # 3h58m12.34s. Preserve the raw error and use its reset hint.
                    match = re.search(r'Please retry in\s+(?:(\d+)h)?(?:(\d+)m)?(\d+(?:\.\d+)?)s', error.get('message',''), re.I)
                    if match:
                        hours, minutes, seconds = match.groups()
                        delay = int(hours or 0)*3600 + int(minutes or 0)*60 + float(seconds) + 60
                        report['retry_not_before_utc'] = (datetime.now(timezone.utc)+timedelta(seconds=delay)).isoformat()
                break
    finally:
        pipe.close()
    report.update(completed_cases=len(report['rows']), passed=sum(r['passed'] for r in report['rows']),
                  physical_calls=sum(r['calls'] for r in report['rows']),
                  complete=len(report['rows'])==2 and all(r['status']!='error' for r in report['rows']),
                  protected_sources_unchanged=all(file_hash(archived_path(p))==h for p,h in source['protected_sources'].items()))
    write_json(out/'summary.json', report)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path)
    parser.add_argument('--job', type=Path)
    args = parser.parse_args()
    if args.job:
        job = read_json(args.job)
        try:
            target = datetime.fromisoformat(job['run_after_utc'])
            job.update(status='waiting', started_at=utc_now())
            write_json(args.job, job)
            while True:
                remaining = (target-datetime.now(timezone.utc)).total_seconds()
                if remaining <= 0: break
                time.sleep(min(60, remaining))
            job.update(status='running', running_at=utc_now()); write_json(args.job, job)
            report = run(archived_path(job['out']), sealed=job)
            job.update(status='complete' if report['complete'] else 'blocked_by_service', result=report, finished_at=utc_now())
        except Exception as exc:
            job.update(status='failed', error_type=type(exc).__name__, finished_at=utc_now())
        write_json(args.job, job)
    else:
        assert args.out is not None, '--out is required'
        run(args.out)


if __name__ == '__main__': main()
