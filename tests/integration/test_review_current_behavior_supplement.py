from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from scripts.audit import review_current_behavior_supplement as reviewer
from src.core.common import read_json, write_json, write_jsonl


class SupplementSummaryTests(unittest.TestCase):
    def test_completed_case_can_fail_review(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root / 'results/experiments/runs/run'
            job = dict(out='results/runs/run', status='complete', source_code={}, input_plan_sha256='input')
            cases = [dict(case_id=case_id) for case_id in reviewer.EXPECTED]
            plan = dict(cases=cases, plan_id='plan', verifier_prompt='prompt', config={},
                        source_code={}, input_plan_sha256='input')
            rows = [dict(case_id=case_id, c_run_id=case_id, status=status, calls=1)
                    for case_id, status in reviewer.EXPECTED.items()]
            traces = [dict(run_id=row['c_run_id'], prompt_versions={'verify': 'prompt'},
                           incremental_usage={'calls': 1}) for row in rows]
            write_json(folder/'plan.json', plan)
            write_json(folder/'summary.json', dict(plan_id='plan', live=True, offline_replay=False,
                       rows=rows, physical_calls=2, protected_sources_unchanged=True))
            write_jsonl(folder/'trace.jsonl', traces)
            with patch.object(reviewer, 'ROOT', root), patch.object(reviewer, 'check_case',
                    side_effect=[[], ['Missing current conclusion']]):
                result = reviewer.review_runs(job)

        self.assertEqual(result['completed_live_cases'], 2)
        self.assertTrue(result['review_complete'])
        self.assertEqual(result['passed'], 1)
        self.assertFalse(result['all_passed'])


class SupplementRetryTests(unittest.TestCase):
    def setUp(self):
        request = dict(system='verify', payload={'question': 'Q'}, schema_sha256='schema', requested_model_id='model')
        self.prior = dict(row={'status': 'error', 'error': {'code': 503, 'retryable': True}},
                          trace={'run_id': 'first', 'llm_calls': [request]})
        self.plan = {'retry_of_c_run_id': 'first'}
        self.trace = {'verification_retry_of': 'first', 'llm_calls': [request.copy()]}

    def test_accepts_same_request_after_retryable_service_error(self):
        reviewer._check_retry(self.plan, self.trace, self.prior)

    def test_rejects_retry_after_success(self):
        self.prior['row'] = {'status': 'answer', 'error': None}
        with self.assertRaises(AssertionError):
            reviewer._check_retry(self.plan, self.trace, self.prior)

    def test_rejects_changed_payload(self):
        self.trace['llm_calls'][-1]['payload'] = {'question': 'different'}
        with self.assertRaises(AssertionError):
            reviewer._check_retry(self.plan, self.trace, self.prior)


class SupplementWatcherTests(unittest.TestCase):
    def test_watch_reviews_waiting_job_then_stops_at_each_terminal_status(self):
        cases = [
            ('complete', [], 'reviewed'),
            ('failed', [], 'live_run_incomplete'),
            ('blocked_by_service', [], 'live_run_incomplete'),
            ('blocked_by_service', ['retry'], 'reviewed'),
        ]
        for status, retry_runs, expected_review in cases:
            with self.subTest(status=status, retry_runs=retry_runs), TemporaryDirectory() as tmp:
                root = Path(tmp)
                job_path, review_path = root/'job.json', root/'review.json'
                report_path, watch_path = root/'report.json', root/'watch.json'
                scheduled = datetime.now(timezone(timedelta(hours=7)))
                job = dict(status='waiting', run_after_bangkok=scheduled.isoformat(),
                           run_after_utc=scheduled.astimezone(timezone.utc).isoformat())
                write_json(job_path, job)
                write_json(report_path, {'artifacts': {}, 'summary': {}})

                def finish_job(_seconds):
                    self.assertEqual(read_json(job_path)['status'], 'waiting')
                    self.assertEqual(read_json(review_path)['status'], 'awaiting_live_results')
                    write_json(job_path, dict(job, status=status, retry_runs=retry_runs))

                attempts = [{'status': 'answer'}, {'status': 'insufficient_evidence'}]
                if retry_runs:
                    attempts.insert(1, {'status': 'error'})
                audit_result = dict(status='reviewed', review_complete=True, all_passed=True,
                                    passed=2, physical_calls=len(attempts), attempts=attempts)
                with patch.multiple(reviewer, ROOT=root, JOB=job_path, REVIEW=review_path,
                                    REPORT=report_path, WATCH=watch_path), patch('sys.argv', ['review', '--watch']), \
                        patch.object(reviewer.time, 'sleep', side_effect=finish_job) as sleep, \
                        patch.object(reviewer, 'review_runs', return_value=audit_result) as audit:
                    reviewer.main()

                sleep.assert_called_once_with(30)
                receipt = read_json(watch_path)
                self.assertEqual(receipt['status'], 'finished')
                self.assertEqual(receipt['review_status'], expected_review)
                review = read_json(review_path)
                self.assertEqual(review['job_status'], status)
                self.assertEqual(review['status'], expected_review)
                self.assertEqual(read_json(report_path)['supplement_review'], review)
                if expected_review == 'reviewed':
                    audit.assert_called_once_with(read_json(job_path))
                else:
                    audit.assert_not_called()
