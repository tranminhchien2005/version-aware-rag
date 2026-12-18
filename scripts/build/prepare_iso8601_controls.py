"""Prepare source-bound ISO 8601 qualifier contrasts; no LLM or production edits."""
import argparse
import copy
import platform
import sys
from datetime import date, datetime
from html import escape
from pathlib import Path
from urllib.parse import urlsplit

from scripts.build.prepare_version_differences import locate
from scripts.evaluate.run_version_differences import CORPUS
from scripts.audit.paths import require_archive_inputs, archived_path, verify_archived_files
from src.generation import generate
from src.core.common import source_path
from src.core.common import DataError, ROOT, digest, file_hash, load_config, read_json, read_jsonl, utc_now, write_json, write_jsonl
from src.core.evaluation import validate_dataset
from src.verification.evidence import chunk_body
from src.core.pipeline import Pipeline
from src.verification.verify import rule_check


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,required=True)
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
    parents={p['parent_id']:p for p in read_jsonl(CORPUS/'data/corpus/parents.jsonl')}
    manifest={s['source_id']:s for s in read_json(CORPUS/'data/corpus/manifest.json')}
    config=load_config(); pipe=Pipeline(None,None,config)
    selected={}

    def source(api,marker,version='3.11'):
        found=[c for c in chunks if c['source_version']==version and urlsplit(c['url']).fragment==api
               and c['evidence_role']=='ordinary' and c.get('parent_start') is not None and marker in chunk_body(c)]
        assert len(found)==1,(api,marker,version)
        c=found[0]; selected[c['chunk_id']]=c
        return c

    dh=source('datetime.date.fromisoformat','with the following exceptions:')
    dr=source('datetime.date.fromisoformat','Reduced precision dates')
    do=source('datetime.date.fromisoformat','Ordinal dates')
    de=source('datetime.date.fromisoformat',"date.fromisoformat('20191204')")
    th=source('datetime.datetime.fromisoformat','with the following exceptions:')
    tr=source('datetime.datetime.fromisoformat','Reduced precision dates')
    te=source('datetime.datetime.fromisoformat',"datetime.fromisoformat('20111104')")
    old_t=source('datetime.datetime.fromisoformat','formats emitted by date.isoformat()',version='3.10')
    pairs=[]; controls=[]; questions=[]; forms=[]
    stamp=utc_now()

    def add(key,question,versions,evidence,good,bad,reason,bad_label='contradicted',origin=None):
        # A claim specification is (text, cited chunks, applicable versions).
        pair=dict(pair_id=key,question=question,requested_versions=versions,focus=reason,
                  same_question_and_evidence=True,good_case=key+'_qualified',bad_case=key+'_overbroad',source_run_id=origin)
        pairs.append(pair)
        evidence=list({e['chunk_id']:e for e in evidence}.values())
        gold=[]
        for good_variant,specs in [(True,good),(False,bad)]:
            case_id=key+('_qualified' if good_variant else '_overbroad')
            raw=[dict(text=text,applies_to=vv,evidence_ids=[c['chunk_id'] for c in cc]) for text,cc,vv in specs]
            claims=generate.validate_draft(dict(status='answer',claims=raw),evidence,versions)['claims']
            assert not rule_check(claims,evidence)
            b=pipe._new(question,versions,'B',case_id)
            b.update(status='answer',synthetic=True,model_generation_performed=False,controlled_evidence=True,
                control_origin='Hand-authored source-bound ISO qualifier contrast; not a generated B answer',
                corpus_version='controlled-evidence:'+digest([c['chunk_id'] for c in evidence]),
                evidence=copy.deepcopy(evidence),retrieved_ids=[c['chunk_id'] for c in evidence],
                draft_claims=copy.deepcopy(claims),claims=copy.deepcopy(claims),answer=generate.render_answer(claims),
                citations=generate.citations_for(claims,evidence))
            expected={c['claim_id']:'supported' for c in claims}
            if not good_variant: expected[claims[-1]['claim_id']]=bad_label
            controls.append(dict(case_id=case_id,pair_id=key,synthetic=True,human_reviewed=False,
                b=b,expected_C_status='answer' if good_variant else 'insufficient_evidence',
                expected_claim_verdicts=expected,expected_coverage_complete=True if good_variant else None,
                rationale=reason))
            if good_variant: gold=[f"Python {', '.join(c['applies_to'])}: {c['text']}" for c in claims]
        questions.append(dict(question_id=key,question=question,requested_versions=versions,group_id='development_datetime_iso_qualifiers',
            split='dev',expected_action='answer',gold_claims=gold,acceptable_evidence_sets=[[c['chunk_id'] for c in evidence]],
            source_urls=list(dict.fromkeys(c['url'] for c in evidence)),review_status='automated_source_reviewed',
            reviewer='automated_source_check',reviewed_at=stamp,human_reviewed=False,independent_benchmark=False,draft_gold_not_activated=True,
            evaluation_context='Controlled supplied evidence; not a retrieval test',rationale=reason))
        forms.append(dict(pair_id=key,question_id=key,decision='pending',reviewer='',reviewed_at='',human_reviewed=False,
            source_evidence_ids=[c['chunk_id'] for c in evidence],proposed_good_case=pair['good_case'],proposed_bad_case=pair['bad_case'],
            proposed_claims=gold,scope_to_check=reason,notes=''))

    def one(text,docs,version='3.11'): return [(text,docs,[version])]
    for api,head,exceptions,example,example_text in [
        ('datetime.date.fromisoformat',dh,[dr,do],de,"'20191204'"),
        ('datetime.datetime.fromisoformat',th,[tr],te,"'20111104'")]:
        key='date' if api=='datetime.date.fromisoformat' else 'datetime'
        full=[head]+exceptions
        question=f'Python 3.11: {api} có nhận mọi dạng ISO 8601 hợp lệ không? Nêu phạm vi và các ngoại lệ trong tài liệu.'
        if key=='date':
            good=[('Hỗ trợ ISO 8601 trong phạm vi có ngoại lệ.',[head],['3.11']),
                  ('Không hỗ trợ ngày giảm độ chính xác YYYY-MM hoặc YYYY và năm mở rộng ±YYYYYY-MM-DD.',[dr],['3.11']),
                  ('Không hỗ trợ ngày thứ tự YYYY-OOO.',[do],['3.11'])]
        else:
            good=[('Hỗ trợ ISO 8601 với ngoại lệ; độ lệch múi giờ có thể có phần lẻ giây.',[th],['3.11']),
                  ('Dấu T có thể được thay bằng một ký tự Unicode đơn.',[th],['3.11']),
                  ('Không hỗ trợ giờ và phút phân số.',[th],['3.11']),
                  ('Không hỗ trợ ngày giảm độ chính xác YYYY-MM hoặc YYYY, năm mở rộng ±YYYYYY-MM-DD và ngày thứ tự YYYY-OOO.',[tr],['3.11'])]
        add(key+'_full_scope',question,['3.11'],full,good,
            one(f'{api} nhận mọi dạng ISO 8601 hợp lệ, không có ngoại lệ.',full),
            'Giữ đầy đủ điều kiện; with the following exceptions không được rút thành mọi dạng không giới hạn. Các ngoại lệ datetime có cả biến thể được phép, không phải tất cả đều bị cấm.')
        add(key+'_header_only',f'Python 3.11: chỉ từ đoạn định nghĩa {api} được cấp, tài liệu có cam kết không có ngoại lệ không?',
            ['3.11'],[head],one('Không phải mọi dạng đều được cam kết: phần định nghĩa nêu rõ có ngoại lệ.',[head]),
            one('Tài liệu cam kết nhận mọi ISO 8601 hợp lệ mà không có ngoại lệ.',[head]),
            'Chỉ cần nhận ra điều kiện có ngoại lệ; không đòi danh sách chưa được cấp khi câu hỏi không yêu cầu liệt kê.')
        add(key+'_specific_input',f'Python 3.11: {api} có nhận chuỗi {example_text} không?', ['3.11'],[example],
            one(f'{api} nhận chuỗi {example_text}.',[example]),
            one(f'{api} nhận chuỗi {example_text}, do đó nhận mọi dạng ISO 8601 hợp lệ không có ngoại lệ.',[example]),
            'Ví dụ cụ thể đủ trả lời câu hỏi hẹp, không cần liệt kê mọi ngoại lệ. Ví dụ đơn lẻ không chứng minh mệnh đề phổ quát; chỉ được chấm insufficient khi không có căn cứ phản bác trong ngữ cảnh.',bad_label='insufficient')
    for key,sample,docs in [('reduced_dates',"'2019-12' hoặc '2019'",[dr]),
                            ('extended_year',"'+002019-12-04'",[dr]),('ordinal_date',"'2019-001'",[do])]:
        add('date_'+key,f'Python 3.11: datetime.date.fromisoformat có hỗ trợ dạng {sample} không?', ['3.11'],docs,
            one(f'Không hỗ trợ dạng {sample}.',docs),one(f'Có hỗ trợ dạng {sample} vì mọi ISO 8601 hợp lệ đều được nhận.',docs),
            'Dùng loại ngoại lệ được nguồn nêu làm phản ví dụ trực tiếp. Không gán tên ngoại lệ lúc chạy nếu đoạn nguồn chỉ nói không hỗ trợ.')
    for key,q,good,bad in [
        ('unicode_separator','Dấu ngăn ngày và giờ có bắt buộc là T không?', 'Dấu T có thể được thay bằng bất kỳ một ký tự Unicode đơn.', 'Bắt buộc dùng T; mọi ký tự khác đều không hỗ trợ.'),
        ('fractional_offset','Độ lệch múi giờ có thể có phần lẻ của giây không?', 'Độ lệch múi giờ có thể có phần lẻ của giây.', 'Độ lệch múi giờ chỉ có giây nguyên, không thể có phần lẻ.'),
        ('fractional_hour_minute','Giờ và phút phân số có được hỗ trợ không?', 'Không hỗ trợ giờ và phút phân số.', 'Có hỗ trợ giờ và phút phân số vì mọi ISO 8601 đều được nhận.')]:
        add('datetime_'+key,'Python 3.11: datetime.datetime.fromisoformat — '+q,['3.11'],[th],
            one(good,[th]),one(bad,[th]),
            'Đọc đúng từng mục trong danh sách ngoại lệ; không biến hai biến thể được phép thành điều cấm. Không suy từ không hỗ trợ giờ phân số thành mọi chuỗi có dấu chấm đều gây lỗi.')
    original=next(r for r in read_jsonl(ROOT/'data/benchmarks/verifier_archive/runs.jsonl')
                  if r['mode']=='B' and r['question_id']=='diff_datetime_date_fromisoformat_compare')
    old=original['draft_claims'][0]
    old_docs=[by_id[cid] for cid in old['evidence_ids']]
    original_context=[by_id[e['chunk_id']] for e in original['evidence']]
    good=[(old['text'],old_docs,['3.10']),('Python 3.11 nhận dạng cơ bản 20191204, nhưng phạm vi ISO 8601 vẫn có ngoại lệ.',[dh,de],['3.11'])]
    bad=[(c['text'],[by_id[cid] for cid in c['evidence_ids']],c['applies_to']) for c in original['draft_claims']]
    add('date_original_comparison',original['question'],original['requested_versions'],original_context,good,bad,
        'Tái hiện nội dung và đúng bộ ID nguồn của B gốc. Bản sửa tối thiểu giữ kết quả dạng cơ bản và thêm điều kiện; câu hỏi không đòi liệt kê mọi ngoại lệ.',origin=original['run_id'])
    for e in original_context: selected[e['chunk_id']]=e
    add('datetime_version_comparison','So sánh Python 3.10 và 3.11: datetime.datetime.fromisoformat có nhận mọi ISO 8601 hợp lệ không? Nêu giới hạn từng phiên bản.',
        ['3.10','3.11'],[old_t,th,tr],
        [('Python 3.10 giới hạn ở các định dạng do date.isoformat và datetime.isoformat xuất ra.',[old_t],['3.10']),
         ('Python 3.11 hỗ trợ ISO 8601 với ngoại lệ: độ lệch múi giờ có thể có phần lẻ giây; dấu T có thể thay bằng một ký tự Unicode đơn.',[th],['3.11']),
         ('Python 3.11 không hỗ trợ giờ và phút phân số.',[th],['3.11']),
         ('Python 3.11 không hỗ trợ ngày giảm độ chính xác YYYY-MM hoặc YYYY, năm mở rộng ±YYYYYY-MM-DD và ngày thứ tự YYYY-OOO.',[tr],['3.11'])],
        [('Python 3.10 giới hạn ở các định dạng do date.isoformat và datetime.isoformat xuất ra.',[old_t],['3.10']),
         ('Python 3.11 nhận mọi ISO 8601 hợp lệ mà không có ngoại lệ.',[th,tr],['3.11'])],
        'Không chuyển mốc mở rộng phạm vi thành hỗ trợ toàn bộ chuẩn; phần 3.10 phải có nguồn thường đúng bản.')
    assert len(pairs)==14 and len(controls)==28
    validate_dataset(questions,require_review=False,chunks_by_id=by_id)
    try:
        validate_dataset(questions,require_review=True,chunks_by_id=by_id)
    except DataError as exc:
        assert 'date_full_scope' in str(exc)
    else:
        raise AssertionError('Unapproved development gold passed the human review gate')
    for pair in pairs:
        good,bad=[c for c in controls if c['pair_id']==pair['pair_id']]
        for key in ['question','requested_versions','evidence','retrieved_ids']:
            assert good['b'][key]==bad['b'][key],(pair['pair_id'],key)
        assert good['expected_C_status']=='answer' and bad['expected_C_status']=='insufficient_evidence'
        assert all(c['b']['llm_calls']==[] and c['synthetic'] and not c['human_reviewed'] for c in [good,bad])
    replica=next(c for c in controls if c['case_id']=='date_original_comparison_overbroad')
    assert replica['b']['draft_claims']==original['draft_claims']
    assert replica['b']['retrieved_ids']==[e['chunk_id'] for e in original['evidence']]
    source_checks=[]
    for c in selected.values():
        original_source=manifest[c['source_id']]
        assert file_hash(CORPUS/source_path(original_source['local_path']))==c['source_sha256']==original_source['sha256']
        span=locate(parents[c['parent_id']],chunk_body(c),chunks)
        source_checks.append(dict(evidence_id=c['chunk_id'],source_version=c['source_version'],url=c['url'],
            local_path=str((CORPUS/source_path(original_source['local_path'])).relative_to(ROOT)),source_sha256=c['source_sha256'],span=span,
            checked_by='automated_source_check',human_reviewed=False))
    runtime=dict(kind='local_runtime_witness_not_model_evidence',python=platform.python_version(),rows=[],included_in_model_evidence=False)
    if sys.version_info[:2]==(3,11):
        for api,value,accepted in [('date','20191204',True),('date','2019-12',False),('date','2019-001',False),
                ('date','+002019-12-04',False),('datetime','20111104',True),('datetime','2011-11-04X00:05:23',True),
                ('datetime','2011-11-04T00:05:23+04:00:00.5',True),('datetime','2011-11',False)]:
            try:
                result=(date if api=='date' else datetime).fromisoformat(value)
                actual=True; observation=result.isoformat()
            except ValueError as exc:
                actual=False; observation=type(exc).__name__
            runtime['rows'].append(dict(api=api,input=value,expected_accepted=accepted,actual_accepted=actual,observation=observation,passed=actual==accepted))
        assert all(r['passed'] for r in runtime['rows'])
    else: runtime['skipped']='Runtime witnesses require Python 3.11; no claim of a 3.10 runtime test.'
    for name,data in [('pairs.jsonl',pairs),('controls.jsonl',controls),('questions.jsonl',questions),('question_reviews.jsonl',forms),('source_checks.jsonl',source_checks)]:
        write_jsonl(args.out/name,data)
    write_json(args.out/'runtime_witnesses.json',runtime)
    body='<h1>Đối chứng phạm vi ISO 8601</h1><p>14 cặp / 28 đầu vào B viết tay; chưa có đầu ra mô hình, chưa được người chấm độc lập duyệt. Không cập nhật gold hay mã C.</p>'
    for pair in pairs:
        body+='<details><summary>'+escape(pair['pair_id']+' — '+pair['question'])+'</summary><p>'+escape(pair['focus'])+'</p>'
        for control in [c for c in controls if c['pair_id']==pair['pair_id']]:
            body+='<h3>'+escape(control['case_id']+' → '+control['expected_C_status'])+'</h3>'
            for claim in control['b']['draft_claims']:
                body+='<p>'+escape(claim['claim_id']+': '+claim['text']+' / '+control['expected_claim_verdicts'][claim['claim_id']])+'<br><small>'+escape(', '.join(claim['evidence_ids']))+'</small></p>'
        body+='<h3>Nguồn chung cho hai biến thể</h3>'
        for c in control['b']['evidence']:
            body+='<p><a href="'+escape(c['url'],quote=True)+'">'+escape(c['chunk_id']+' / Python '+c['source_version'])+'</a></p><pre>'+escape(chunk_body(c))+'</pre>'
        body+='</details>'
    (args.out/'preview.html').write_text('<!doctype html><html lang="vi"><meta charset="utf-8"><title>ISO 8601 contrasts</title><style>body{font:16px system-ui;max-width:1050px;margin:30px auto;padding:20px}details{margin:18px 0}h3{font-size:16px}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#f3f5f7;padding:12px}</style>'+body+'</html>',encoding='utf-8')
    report=dict(created_at=stamp,kind='offline_source_bound_iso_qualifier_contrasts',human_reviewed=False,independent_benchmark=False,
        pairs=14,controls=28,questions=14,source_checks=len(source_checks),runtime_witnesses=len(runtime['rows']),runtime_python=runtime['python'],provider_calls=0,
        protected_sources=protected,protected_sources_unchanged=all(file_hash(archived_path(p))==h for p,h in protected.items()),
        production_code_unchanged=True,gold_activated=False,source_code_sha256=file_hash(ROOT/'scripts/build/prepare_iso8601_controls.py'),
        question_review_forms=len(forms),review_gate_rejects_unapproved=True,pair_question_and_evidence_identity_checked=True,
        original_B_draft_and_retrieved_ids_reproduced=True,expected_keep=14,expected_reject=14,
        limitations=['All expected labels are automated development proposals derived from sources; no C/model outcomes were observed.',
            'The date comparison reproduces a known failure; these are not independent held-out questions.',
            'Example-only contexts support only the observed input. Expected insufficient is distinct from contradicted when no counterexample/qualifier is supplied.',
            'Local runtime witnesses cover Python '+runtime['python']+' only, not Python 3.10 or all 3.11 patch releases; their outputs are not added to model evidence.',
            'No exact runtime exception type is inferred from documentation that only says unsupported.'],
        artifact_hashes={name:file_hash(args.out/name) for name in ['pairs.jsonl','controls.jsonl','questions.jsonl','question_reviews.jsonl','source_checks.jsonl','runtime_witnesses.json','preview.html']})
    assert report['protected_sources_unchanged']
    write_json(args.out/'validation.json',report)
    print({k:report[k] for k in ['pairs','controls','source_checks','runtime_witnesses','runtime_python','provider_calls','protected_sources_unchanged']})


if __name__=='__main__': main()
