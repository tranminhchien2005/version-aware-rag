"""Development regression of lifecycle scope; immutable source evidence and old runs."""
import argparse
import copy
from pathlib import Path

from scripts.audit.check_choice_coverage import INPUTS, cases_from
from scripts.audit.check_history_answers import ControlPipeline, FixedContext
from scripts.evaluate.run_version_differences import CORPUS
from scripts.audit.paths import require_archive_inputs, archived_path
from src.generation import generate
from src.verification import verify
from src.core.common import (ROOT, digest, file_hash, load_config, load_environment,
                        read_json, read_jsonl, utc_now, write_json)
from src.core.pipeline import Pipeline


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--probe-310", action="store_true")
    args = parser.parse_args()
    require_archive_inputs(parser, *INPUTS.values(), "results/audits/proposition_verification_20261127.json",
                           CORPUS / "data/corpus/chunks.jsonl")
    args.out.mkdir(parents=True, exist_ok=False)
    load_environment()
    from src.retrieval.embedding import SentenceEmbedder
    from src.retrieval.retrieve import Retriever
    from src.generation.llm_client import GeminiClient
    config = load_config()
    searcher = Retriever.load(CORPUS, SentenceEmbedder(config), config)
    records = {key: read_jsonl(ROOT / path) for key, path in INPUTS.items()}
    old_b = [r for r in records['versions'] if r['mode']=='B' and r['question_id'].startswith('diff_random_sample_')]
    replays = cases_from(records)
    protected = dict(read_json(ROOT/'results/audits/proposition_verification_20261127.json')['protected_sources'])
    protected.update({path:file_hash(ROOT/path) for path in INPUTS.values()})
    questions = [dict(question_id=b['question_id'], question=b['question'], versions=b['requested_versions']) for b in old_b]
    plan = dict(created_at=utc_now(), kind='post_hoc_deprecation_regression_not_independent_benchmark',
        human_reviewed=False, run_mode='probe_310' if args.probe_310 else 'full', questions=questions, replays=replays, config=config,
        source_code={p:file_hash(ROOT/p) for p in ['src/generation/generate.py','src/verification/verify.py','src/retrieval/retrieve.py','src/core/pipeline.py','scripts/audit/check_deprecation.py']},
        prompts=dict(generate=generate.prompt_version(),verify=verify.prompt_version()), protected_sources=protected,
        reference={'3.10':'Accepts a set, but its use is deprecated since 3.9; future restriction is not current rejection.',
                   '3.11':'Requires a sequence; automatic set conversion removed.'},
        controls={'old_310':'insufficient_evidence','old_311':'answer','old_compare':'insufficient_evidence',
                  'future_note_only':'insufficient_evidence','false_ban_310':'insufficient_evidence','false_accept_311':'insufficient_evidence'})
    plan['plan_id']=digest(plan)
    write_json(args.out/'plan.json',plan)
    report=dict(created_at=utc_now(),plan_id=plan['plan_id'],retrieval=[],new=[],controls=[],replays=[])
    for q in questions:
        for mode in 'AB':
            evidence=searcher.search(q['question'],q['versions'],mode)
            report['retrieval'].append(dict(question_id=q['question_id'],mode=mode,ids=[e['chunk_id'] for e in evidence],
                definitions=[e['chunk_id'] for e in evidence if e.get('parent_start')==0 and e['url'].endswith('#random.sample')]))
    # Source completeness of the existing expanded set is checked offline too.
    expanded=[]
    for split in ['dev','test']:
        for q in read_jsonl(ROOT/('data/benchmarks/expanded_20261126/'+split+'.jsonl')):
            if q['expected_action']=='answer':
                ids={e['chunk_id'] for e in searcher.search(q['question'],q['requested_versions'],'B')}
                expanded.append(any(set(group)<=ids for group in q['acceptable_evidence_sets']))
    report['expanded_source_sets']=dict(hits=sum(expanded),checked=len(expanded))
    def save(): write_json(args.out/'summary.json',report)
    save()
    if not args.live: return
    pipe=Pipeline(searcher,lambda:GeminiClient(config),config,log_path=args.out/'trace.jsonl')
    def row(r,group,expected=None):
        report[group].append(dict(question_id=r['question_id'],run_id=r['run_id'],mode=r['mode'],status=r['status'],
            expected_status=expected,passed=r['status']==expected if expected else None,answer=r['answer'],
            verification=r['verification'],question_coverage=r.get('question_coverage'),error=r['error'],
            calls=r['incremental_usage']['calls'] if r['mode']=='C' else r['usage']['calls']))
        print(group,r['question_id'],r['mode'],r['status'],flush=True)
        save()
    try:
        if args.probe_310:
            q=next(q for q in questions if q['versions']==['3.10'])
            b=pipe.run(q['question'],q['versions'],'B',q['question_id'])
            row(b,'new'); row(pipe.verify_b(b),'new')
            report.update(physical_calls=sum(r['calls'] for r in report['new']),final_errors=sum(r['status']=='error' for r in report['new']),
                protected_sources_unchanged=all(file_hash(archived_path(p))==h for p,h in protected.items()))
            save()
            return
        for q in questions:
            for r in pipe.run_paired(q['question'],q['versions'],q['question_id']): row(r,'new')
        for b in old_b:
            expected='answer' if b['requested_versions']==['3.11'] else 'insufficient_evidence'
            row(pipe.verify_b(b),'controls',expected)
        for suffix,version,text in [('false_ban_310','3.10','random.sample in Python 3.10 rejects set populations and requires a sequence.'),
                                    ('false_accept_311','3.11','random.sample in Python 3.11 still accepts sets directly; sequence-only is only a future warning.')]:
            q=next(q for q in questions if q['versions']==[version])
            evidence=searcher.search(q['question'],[version],'B')
            control=ControlPipeline(None,pipe._get_client(),config,log_path=args.out/'trace.jsonl')
            b=control._new(q['question'],[version],'B',suffix)
            claims=[dict(claim_id='c1',text=text,applies_to=[version],evidence_ids=[e['chunk_id'] for e in evidence])]
            b.update(status='answer',evidence=evidence,retrieved_ids=[e['chunk_id'] for e in evidence],draft_claims=claims,claims=copy.deepcopy(claims),
                     corpus_version=searcher.corpus_version,control_origin='Intentionally false synthetic B claim on real source evidence')
            row(control.verify_b(b),'controls','insufficient_evidence')
        q=next(q for q in questions if q['versions']==['3.10'])
        evidence=[e for e in searcher.chunks if e['url'].endswith('#random.sample') and e['source_version']=='3.10'
                  and e.get('atomic_version_note') and 'Deprecated since version' in e['text']]
        control=ControlPipeline(FixedContext(evidence,searcher.corpus_version),pipe._get_client(),config,log_path=args.out/'trace.jsonl')
        row(control.run(q['question'],['3.10'],'B','future_note_only'),'controls','insufficient_evidence')
        for case in replays:
            b=case['b']; before=digest(b)
            c=pipe.verify_b(b)
            assert digest(b)==before and c['draft_claims']==b['draft_claims'] and c['evidence']==b['evidence']
            row(c,'replays',case['expected_status'])
    finally: pipe.close()
    report.update(physical_calls=sum(r['calls'] for group in ['new','controls','replays'] for r in report[group]),
        final_errors=sum(r['status']=='error' for group in ['new','controls','replays'] for r in report[group]),
        protected_sources_unchanged=all(file_hash(archived_path(p))==h for p,h in protected.items()))
    save()


if __name__=='__main__': main()
