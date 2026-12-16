"""Retry only a service-failed supplement case, preserving every prior attempt."""
import argparse
import copy
from pathlib import Path

from scripts.audit.paths import archived_path, verify_archived_files
from src.verification import verify
from src.core.common import ROOT, digest, file_hash, load_config, load_environment, read_json, read_jsonl, utc_now, write_json
from src.generation.llm_client import GeminiClient
from src.core.pipeline import Pipeline
from scripts.evaluate.supplement_current_behavior import INPUT

JOB = ROOT/'results/audits/current_behavior_supplement_job_20261128.json'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    job = read_json(JOB)
    assert job['status'] == 'blocked_by_service'
    source_folder = archived_path((job.get('retry_runs') or [job['out']])[-1])
    summary = read_json(source_folder/'summary.json')
    failed = [r for r in summary['rows'] if r['status'] == 'error' and (r.get('error') or {}).get('retryable')]
    assert len(failed) == 1 and failed[0]['case_id'] == 'warning_only_both', 'Retry only the unresolved service error'
    row = failed[0]
    base_plan = read_json(archived_path(job['out'])/'plan.json')
    case = next(c for c in base_plan['cases'] if c['case_id'] == row['case_id'])
    previous = next(c for c in read_jsonl(source_folder/'trace.jsonl') if c['run_id'] == row['c_run_id'])
    state = job['source_code']
    verify_archived_files(state)
    if file_hash(INPUT) != job['input_plan_sha256']:
        raise ValueError('Input plan changed since the original run')
    assert verify.prompt_version() == base_plan['verifier_prompt']
    load_environment()
    config = load_config()
    assert config == base_plan['config']
    client = GeminiClient(config)
    client.attempts = 3  # Bounded provider backoff for temporary 503; never regenerate B.
    assert client.model_id == summary['model_id']
    out = args.out.resolve()
    out.relative_to(ROOT)
    out.mkdir(parents=True, exist_ok=False)
    artifacts = {name:file_hash(source_folder/name) for name in ['plan.json','summary.json','trace.jsonl']}
    plan = dict(created_at=utc_now(), kind='single_service_retry_not_independent_benchmark', cases=[case],
        source_code=state, verifier_prompt=verify.prompt_version(), config=config,
        input_plan_sha256=job['input_plan_sha256'], parent_plan_id=base_plan['plan_id'],
        retry_of_c_run_id=previous['run_id'], source_run=source_folder.relative_to(ROOT).as_posix(),
        prior_artifact_hashes=artifacts, maximum_provider_attempts=3)
    plan['plan_id'] = digest(plan)
    write_json(out/'plan.json', plan)
    pipe = Pipeline(None, client, config, log_path=out/'trace.jsonl')
    b = copy.deepcopy(case['b']); before = digest(b)
    try:
        c = pipe.verify_b(b, previous_c=previous)
    finally:
        pipe.close()
    assert digest(b) == before and c['draft_claims'] == b['draft_claims'] and c['evidence'] == b['evidence']
    assert c['llm_calls'][-1]['payload'] == previous['llm_calls'][-1]['payload']
    assert all(file_hash(source_folder/name) == h for name,h in artifacts.items())
    result = dict(created_at=utc_now(), plan_id=plan['plan_id'], model_id=client.model_id, planned_cases=1,
        live=True, offline_replay=False, rows=[dict(case_id=case['case_id'], b_run_id=b['run_id'],
            c_run_id=c['run_id'], expected_status=case['expected_status'], status=c['status'],
            passed=c['status']==case['expected_status'], verification=c['verification'],
            question_coverage=c.get('question_coverage'), semantic_question_coverage=c.get('semantic_question_coverage'),
            error=c['error'], calls=c['incremental_usage']['calls'])], completed_cases=1,
        physical_calls=c['incremental_usage']['calls'], passed=int(c['status']==case['expected_status']),
        complete=c['status']!='error', prior_attempt_artifacts_unchanged=True,
        protected_sources_unchanged=all(file_hash(archived_path(p))==h for p,h in read_json(INPUT)['protected_sources'].items()),
        sealed_code_unchanged=all(file_hash(archived_path(p))==h for p,h in state.items()))
    write_json(out/'summary.json', result)
    job.setdefault('retry_runs', []).append(out.relative_to(ROOT).as_posix())
    job['retry_updated_at'] = utc_now()
    write_json(JOB, job)  # Original status/result/503 remain the history of the first run.
    print(case['case_id'], c['status'], 'calls', result['physical_calls'], flush=True)


if __name__ == '__main__':
    main()
