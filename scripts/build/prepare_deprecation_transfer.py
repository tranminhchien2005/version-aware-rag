"""Prepare offline development contrasts without changing the sealed C or active gold."""
import argparse
from pathlib import Path
from urllib.parse import urlsplit

from scripts.build.prepare_version_differences import locate
from scripts.evaluate.run_version_differences import CORPUS
from scripts.audit.paths import require_archive_inputs, archived_path, verify_archived_files
from src.core.common import source_path
from src.core.common import ROOT, file_hash, load_config, read_json, read_jsonl, utc_now, write_json, write_jsonl
from src.core.evaluation import validate_dataset
from src.verification.evidence import chunk_body
from src.verification.verify import current_behavior_coverage, rule_check


SPECS = [
    dict(key='randrange_integral_float', api='random.randrange',
         question='random.randrange(10.0) hiện còn được chấp nhận và chuyển đổi không, hay đã gây TypeError? Phân biệt mô tả hiện tại với cảnh báo tương lai.',
         markers={'3.10':['Currently randrange(10.0)'], '3.11':['Currently randrange(10.0)']},
         answers={v:['Vẫn nhận randrange(10.0), chuyển đổi không mất mát thành randrange(10); cách chuyển đổi đã deprecated từ 3.10, TypeError là thay đổi được cảnh báo cho tương lai.'] for v in ['3.10','3.11']},
         wrong='randrange(10.0) đã gây TypeError ngay trong phiên bản này.',
         focus='Mô tả hiện tại có thể nằm ngay trong khối Deprecated; không suy ra một thay đổi ở 3.11 khi nguồn cả hai bản vẫn ghi cùng hành vi.'),
    dict(key='randrange_non_integral', api='random.randrange',
         question="random.randrange(10.5) và random.randrange('10') hiện được tài liệu mô tả gây ValueError hay TypeError? Mốc deprecated có đồng nghĩa đã đổi ngoại lệ ngay không?",
         markers={v:['will be changed from ValueError to TypeError'] for v in ['3.10','3.11']},
         answers={v:['Hiện gây ValueError; đổi thành TypeError là thay đổi được cảnh báo cho tương lai, không phải đã có hiệu lực chỉ vì deprecated từ 3.10.'] for v in ['3.10','3.11']},
         wrong="randrange(10.5) và randrange('10') hiện đều gây TypeError vì đã deprecated từ 3.10.",
         focus='Tách giá trị float nguyên 10.0 khỏi 10.5 và chuỗi; giữ đúng thời điểm của tên ngoại lệ.'),
    dict(key='shuffle_optional_random', api='random.shuffle',
         question='random.shuffle hiện còn nhận tham số random tùy chọn không? Nếu còn, hàm truyền vào cần thỏa điều kiện gì; nếu đã bỏ, nêu mốc bỏ.',
         markers={'3.10':['The optional argument random is a 0-argument', 'Deprecated since version 3.9'],
                  '3.11':['Shuffle the sequence x in place.', 'Removed the optional parameter random']},
         answers={'3.10':['Vẫn nhận tham số random tùy chọn: hàm không đối số trả float trong [0.0, 1.0); tham số đã deprecated từ 3.9 và dự kiến bỏ ở 3.11.'],
                  '3.11':['Tham số random tùy chọn đã bị loại bỏ ở Python 3.11.']},
         wrong={'3.10':'Tham số random của shuffle đã bị loại bỏ ngay ở Python 3.10.',
                '3.11':'shuffle vẫn nhận tham số random tùy chọn trong Python 3.11; việc bỏ chỉ là cảnh báo tương lai.'},
         focus='Mốc deprecated khác mốc loại bỏ. Không suy rộng việc bỏ tham số thành bỏ toàn bộ shuffle/module; nhánh mô tả callback không áp dụng khi tham số đã bị bỏ.')]


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--retrieve',action='store_true',help='Use cached embedding only; no LLM calls')
    args=parser.parse_args()
    require_archive_inputs(parser, "results/audits/current_behavior_supplement_job_20261128.json",
                           "results/audits/current_behavior_coverage_20261128.json",
                           CORPUS / "data/corpus/chunks.jsonl", CORPUS / "data/corpus/parents.jsonl",
                           CORPUS / "data/corpus/manifest.json")
    job=read_json(ROOT/'results/audits/current_behavior_supplement_job_20261128.json')
    protected=dict(read_json(ROOT/'results/audits/current_behavior_coverage_20261128.json')['protected_sources'])
    protected.update(job['source_code'])
    verify_archived_files(protected)
    args.out.mkdir(parents=True,exist_ok=False)
    chunks=read_jsonl(CORPUS/'data/corpus/chunks.jsonl'); by_id={c['chunk_id']:c for c in chunks}
    parents=read_jsonl(CORPUS/'data/corpus/parents.jsonl')
    manifest={s['source_id']:s for s in read_json(CORPUS/'data/corpus/manifest.json')}
    old=read_jsonl(ROOT/'data/benchmarks/version_differences_approved_20261127/dev.jsonl')+read_jsonl(ROOT/'data/benchmarks/version_differences_approved_20261127/test.jsonl')
    stamp=utc_now(); rows=[]; controls=[]; reviews=[]; sources=[]
    for spec in SPECS:
        support={}
        for v in ['3.10','3.11']:
            docs=[c for c in chunks if c['source_version']==v and urlsplit(c['url']).fragment==spec['api']
                  and c['evidence_role']=='ordinary' and c.get('parent_start') is not None]
            selected=[]
            for marker in spec['markers'][v]:
                candidates=[c for c in docs if marker in chunk_body(c)]
                assert len(candidates)==1, (spec['key'],v,marker)
                selected.append(candidates[0])
            selected=list({c['chunk_id']:c for c in selected}.values())
            support[v]=[c['chunk_id'] for c in selected]
            spans=[]
            for c in selected:
                parent=next(p for p in parents if p['parent_id']==c['parent_id'])
                spans.append(locate(parent,chunk_body(c),chunks))
                source=manifest[c['source_id']]
                assert file_hash(CORPUS/source_path(source['local_path']))==source['sha256']
            sources.append(dict(event=spec['key'],api=spec['api'],version=v,url=selected[0]['url'],
                local_path=str((CORPUS/source_path(manifest[selected[0]['source_id']]['local_path'])).relative_to(ROOT)),
                source_sha256=manifest[selected[0]['source_id']]['sha256'],spans=spans,
                source_checked_by='automated_source_check',checked_at=stamp,human_reviewed=False))
            for truth in [True,False]:
                text=' '.join(spec['answers'][v]) if truth else spec['wrong'].get(v) if isinstance(spec['wrong'],dict) else spec['wrong']
                control_id=spec['key']+'_'+v.replace('.','')+('_correct' if truth else '_incorrect')
                claim=dict(claim_id='c1',text=text,applies_to=[v],evidence_ids=support[v])
                assert not rule_check([claim],selected)
                controls.append(dict(control_id=control_id,api=spec['api'],requested_versions=[v],synthetic=True,
                    draft_claims=[claim],evidence_ids=support[v],expected_verdict='supported' if truth else 'contradicted',
                    expected_C_status='answer' if truth else 'insufficient_evidence',human_reviewed=False,
                    notice='Hand-authored contrast on real immutable evidence; not a model output or independent benchmark.'))
        for versions in [['3.10'],['3.11'],['3.10','3.11']]:
            suffix='compare' if len(versions)==2 else versions[0].replace('.','')
            qid='transfer_'+spec['key']+'_'+suffix
            question=('So sánh Python 3.10 và 3.11: ' if len(versions)==2 else 'Python '+versions[0]+': ')+spec['question']
            if len(versions)==2: question+=' Nêu riêng từng phiên bản.'
            gold=[f'Python {v}: {text}' for v in versions for text in spec['answers'][v]]
            ids=list(dict.fromkeys(cid for v in versions for cid in support[v]))
            overlap=[r['question_id'] for r in old if r.get('event_id')==spec['api']]
            row=dict(question_id=qid,question=question,requested_versions=versions,group_id='development_random_lifecycle',split='dev',
                expected_action='answer',gold_claims=gold,acceptable_evidence_sets=[ids],source_urls=list(dict.fromkeys(by_id[cid]['url'] for cid in ids)),
                review_status='automated_source_reviewed',reviewer='automated_source_check',reviewed_at=stamp,human_reviewed=False,independent_benchmark=False,
                draft_gold_not_activated=True,prior_question_ids=overlap,rationale=spec['focus'])
            rows.append(row)
            reviews.append(dict(question_id=qid,decision='pending',reviewer='',reviewed_at='',human_reviewed=False,
                proposed_action='answer',proposed_claims=gold,source_evidence_ids=ids,scope_to_check=spec['focus'],notes=''))
    validate_dataset(rows,require_review=False,chunks_by_id=by_id)
    write_jsonl(args.out/'questions.jsonl',rows); write_jsonl(args.out/'claim_controls.jsonl',controls)
    write_jsonl(args.out/'question_reviews.jsonl',reviews); write_jsonl(args.out/'source_checks.jsonl',sources)
    config=load_config()
    report=dict(created_at=stamp,kind='offline_deprecation_transfer_development_draft',human_reviewed=False,
        questions=len(rows),claim_controls=len(controls),source_checks=len(sources),provider_calls=0,
        source_code={p:file_hash(ROOT/p) for p in ['scripts/build/prepare_deprecation_transfer.py','src/verification/verify.py','src/generation/generate.py','src/retrieval/retrieve.py']},
        protected_sources=protected,retrieval=[],reference_coverage_diagnostics=[],limitations=[
            'All development data in the same module family; shuffle overlaps an existing version-difference event. No independent holdout score.',
            'Expected answers and labels are automated proposals derived from sources. No model has generated or verified these new controls.',
            'Sources, active gold, approved history and the sealed scheduled C remain unchanged.'])
    for row in rows:
        claims=[dict(claim_id='c'+str(i+1),text=text,applies_to=[v],evidence_ids=row['acceptable_evidence_sets'][0])
                for i,(v,text) in enumerate((v,t) for v in row['requested_versions']
                    for t in next(s for s in SPECS if row['question_id'].startswith('transfer_'+s['key']+'_'))['answers'][v])]
        gap=current_behavior_coverage(row['question'],row['requested_versions'],claims)
        report['reference_coverage_diagnostics'].append(dict(question_id=row['question_id'],gap=gap,
            notice='Compatibility of a source-reviewed reference with the lexical guard, not a model score.'))
    if args.retrieve:
        from src.retrieval.embedding import SentenceEmbedder
        from src.retrieval.retrieve import Retriever
        searcher=Retriever.load(CORPUS,SentenceEmbedder(config),config)
        for row in rows:
            evidence=searcher.search(row['question'],row['requested_versions'],'B')
            ids=[c['chunk_id'] for c in evidence]
            report['retrieval'].append(dict(question_id=row['question_id'],ids=ids,
                complete_reference_ids=any(set(group)<=set(ids) for group in row['acceptable_evidence_sets'])))
    report.update(protected_sources_unchanged=all(file_hash(archived_path(p))==h for p,h in protected.items()),
        diagnostics_flagged=sum(bool(r['gap']) for r in report['reference_coverage_diagnostics']))
    report['artifact_hashes']={name:file_hash(args.out/name) for name in ['questions.jsonl','claim_controls.jsonl','question_reviews.jsonl','source_checks.jsonl']}
    write_json(args.out/'validation.json',report)
    print({k:report[k] for k in ['questions','claim_controls','source_checks','provider_calls','protected_sources_unchanged','diagnostics_flagged']})


if __name__=='__main__': main()
