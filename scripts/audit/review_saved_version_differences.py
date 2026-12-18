"""Build an error matrix from saved source annotations.

Keep automated annotations separate from approved scores and C verdicts.
"""
import argparse
from collections import Counter
from html import escape
from pathlib import Path

from scripts.evaluate.run_version_differences import CORPUS
from scripts.audit.paths import require_archive_inputs, archived_path, verify_archived_files
from src.core.common import ROOT, digest, file_hash, read_json, read_jsonl, utc_now, write_json, write_jsonl
from src.core.version_policy import eligible

ANNOTATIONS = ROOT/'results/audits/version_diff_annotations_20261128.json'
RUNS = ROOT/'data/benchmarks/verifier_archive/runs.jsonl'
OUT = ROOT/'results/audits/reviews/version_diff_20261128'


def inputs():
    questions=[q for s in ['dev','test'] for q in read_jsonl(ROOT/('data/benchmarks/version_differences_approved_20261127/'+s+'.jsonl'))]
    records=read_jsonl(RUNS)
    assert len(questions)==36 and len(records)==108 and not any(r['synthetic'] for r in records)
    by_q={q['question_id']:q for q in questions}
    assert {(r['question_id'],r['mode']) for r in records}=={(q['question_id'],m) for q in questions for m in 'ABC'}
    for c in [r for r in records if r['mode']=='C']:
        b=next(r for r in records if r['run_id']==c['paired_b_run_id'])
        assert b['mode']=='B' and b['question_id']==c['question_id'] and b['draft_claims']==c['draft_claims'] and b['evidence']==c['evidence']
    return questions, records, by_q


def tags(qid, mode, grade, context_ok, status):
    result=[]
    if not context_ok: result.append('retrieval_missing_required_fact')
    if grade=='F': result.append('generation_refusal_with_sufficient_context' if mode!='C' else 'propagated_generation_refusal_with_sufficient_context')
    if grade=='V': result.append('verifier_false_block_choice')
    if status=='answer':
        if qid=='diff_random_sample_310' or (qid=='diff_random_sample_compare' and mode=='A'):
            result.append('deprecation_future_as_current')
        if qid=='diff_random_sample_compare' and mode in 'BC': result.append('missing_current_conclusion')
        if qid=='diff_datetime_date_fromisoformat_compare' and mode in 'BC': result.append('universal_claim_drops_exceptions')
        if qid in ['diff_datetime_datetime_fromisoformat_310','diff_datetime_datetime_fromisoformat_311']:
            result.append('missing_scope_or_limit_conclusion')
        if grade=='G': result.append('citation_fragment_missing_continuation' if 'sqlite3' in qid else 'citation_does_not_prove_absence')
        if qid=='diff_typing_Self_compare' and mode=='A': result.append('irrelevant_extra_citation')
    return result


def claim_review(qid, mode, claim):
    label='supported'; note='Đã đối chiếu nội dung và phạm vi phiên bản với các đoạn được claim dẫn.'
    if qid=='diff_random_sample_310' or (qid=='diff_random_sample_compare' and mode=='A' and claim['claim_id']=='c1'):
        label='unsupported_current_inference'
        note='Nguồn được dẫn là cảnh báo tương lai; không chứng minh hạn chế hiện tại. Định nghĩa 3.10 vẫn nhận sequence hoặc set.'
    if qid=='diff_datetime_date_fromisoformat_compare' and mode in 'BC' and claim['claim_id']=='c2':
        label='overgeneralized'
        note='Nguồn nói any valid ISO 8601 WITH THE FOLLOWING EXCEPTIONS; claim bỏ giới hạn và nói bất kỳ định dạng hợp lệ nào.'
    if ((qid=='diff_sqlite3_threadsafety_311' and claim['claim_id']=='c2')
            or (qid=='diff_sqlite3_threadsafety_compare' and mode in 'BC' and claim['claim_id']=='c3')):
        label='partial_in_cited_chunk'
        note='ID được dẫn dừng ở default threading mode the; phần underlying SQLite library is compiled with ở ch_d264b6e53a1d2050583c không được claim này dẫn. Nội dung có trong section được liên kết và trong ngữ cảnh.'
    if qid=='diff_enum_StrEnum_compare' and mode=='A' and claim['claim_id']=='c1':
        label='partial_in_cited_chunk'
        note='Ví dụ tự định nghĩa StrEnum hỗ trợ ý kết hợp str, chưa chứng minh API chuẩn vắng mặt. hist_1ce818dd417e60615765 có trong ngữ cảnh nhưng không được claim dẫn.'
    if qid=='diff_random_sample_compare' and mode in 'BC' and claim['claim_id']=='c1':
        note='Đúng như một bản thuật lại cảnh báo tương lai; chưa kết luận hành vi hiện tại 3.10 mà câu hỏi yêu cầu.'
    links=[]
    for cid in claim['evidence_ids']:
        relevance='supports_part_or_all_of_claim'
        if cid=='ch_db61cc3ad6164f9d098c' and qid=='diff_typing_Self_compare' and mode=='A':
            relevance='irrelevant_to_Self_absence'
        links.append(dict(evidence_id=cid,relevance=relevance))
    return dict(claim_id=claim['claim_id'],text=claim['text'],applies_to=claim['applies_to'],evidence_ids=claim['evidence_ids'],
                cited_chunk_support=label,rationale=note,links=links)


def html_page(title, body):
    return '<!doctype html><html lang="vi"><meta charset="utf-8"><title>'+escape(title)+'</title><style>body{font:16px system-ui;max-width:1200px;margin:32px auto;padding:0 20px;color:#222}table{border-collapse:collapse;width:100%;margin:16px 0}td,th{border:1px solid #bbb;text-align:left;padding:8px;vertical-align:top}th{background:#eef2f5}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#f6f6f6;padding:12px}details{margin:14px 0}small{color:#555}</style><body><h1>'+escape(title)+'</h1>'+body+'</body></html>'


def review():
    OUT.mkdir(parents=True,exist_ok=False)
    questions, records, by_q=inputs()
    annotation=read_json(ANNOTATIONS)
    assert set(annotation['questions'])==set(by_q)
    protected=dict(read_json(ROOT/'results/audits/deprecation_scope_20261127.json')['protected_sources'])
    protected.update(read_json(ROOT/'results/audits/current_behavior_supplement_job_20261128.json')['source_code'])
    verify_archived_files(protected)
    corpus={c['chunk_id']:c for c in read_jsonl(CORPUS/'data/corpus/chunks.jsonl')}
    sources={}; reviews=[]; stamp=utc_now()
    for r in records:
        q=by_q[r['question_id']]; a=annotation['questions'][q['question_id']]
        grade=a['grades']['ABC'.index(r['mode'])]
        assert (r['status']=='answer')==(grade in 'CGW')
        missing_context=(grade in ['R','J'] or q['question_id'].startswith('diff_datetime_datetime_fromisoformat_')
                         or q['question_id'] in ['diff_random_sample_310','diff_random_sample_compare'])
        claim_rows=[]
        for claim in r['draft_claims']:
            item=claim_review(q['question_id'],r['mode'],claim)
            for cid in claim['evidence_ids']:
                e=next(e for e in r['evidence'] if e['chunk_id']==cid)
                assert all(e[k]==corpus[cid][k] for k in ['text','url','source_version','evidence_role','history_targets'])
                assert any(eligible(e,v) for v in claim['applies_to'])
                sources[cid]={k:e[k] for k in e if k!='score'}
            claim_rows.append(item)
        if r['status']=='answer' and grade in 'CG':
            assert (all(c['cited_chunk_support']=='supported' for c in claim_rows))==(grade=='C')
        rows=dict(run_id=r['run_id'],question_id=q['question_id'],mode=r['mode'],split=q['split'],event_id=q['event_id'],
            question=q['question'],system_status=r['status'],grade=grade,review_status='codex_source_reviewed',human_reviewed=False,
            human_approval_pending=True,reviewer='Codex',reviewed_at=stamp,requirement=a['requirement'],rationale=a['reason'],
            content_correct_complete=(grade in 'CG') if r['status']=='answer' else None,
            citation_bound_complete=(grade=='C') if r['status']=='answer' else None,
            context_retrieval_sufficient=not missing_context,
            context_refusal_justified=(grade in ['R','J']) if r['status']=='insufficient_evidence' else None,
            task_success=grade in 'CG',grounded_task_success=grade=='C',
            error_tags=tags(q['question_id'],r['mode'],grade,not missing_context,r['status']),claims_review=claim_rows,
            claim_scope='published' if r['status']=='answer' else 'unpublished_draft_only',
            record_sha256=digest(r),paired_b_run_id=r.get('paired_b_run_id'))
        reviews.append(rows)
    assert len(sources)==43
    write_jsonl(OUT/'source_reviews.jsonl',reviews)
    write_jsonl(OUT/'cited_sources.jsonl',list(sources.values()))
    # Full section references are separate from the original retrieved context.
    parents=[p for p in read_jsonl(CORPUS/'data/corpus/parents.jsonl') if p['url'].endswith((
        '#datetime.date.fromisoformat','#datetime.datetime.fromisoformat','#random.sample','#sqlite3.threadsafety','#others'))]
    write_jsonl(OUT/'reference_sections_not_original_context.jsonl',parents)
    body='<p>Đối chiếu tự động, chưa được người chấm độc lập xác nhận. 36 câu / 108 bản ghi gốc; không gộp các lượt hồi quy sau sửa. Nhãn gốc nằm trong tệp annotations; nhãn C không được dùng làm đáp án chuẩn.</p>'
    body+='<p>Nội dung đúng/đủ và căn cứ trong các ID nguồn được từng claim dẫn được xét riêng. Phạm vi được hỏi quyết định độ đầy đủ; không bắt buộc lặp mọi chi tiết trong gold nếu câu không hỏi. Từ chối vì thiếu ngữ cảnh không bị gọi là khẳng định sai.</p>'
    for q in questions:
        rr=[r for r in reviews if r['question_id']==q['question_id']]
        body+='<details><summary>'+escape(q['question_id']+' — '+q['question'])+'</summary><p>'+escape(rr[0]['requirement'])+'</p><p>'+escape(rr[0]['rationale'])+'</p>'
        body+='<table><tr><th>Mode</th><th>Trạng thái</th><th>Nội dung đúng, đủ</th><th>Đủ căn cứ trong ID dẫn</th><th>Nguồn đủ trong ngữ cảnh</th><th>Nhóm lỗi</th></tr>'
        for row in rr:
            body+='<tr>'+''.join('<td>'+escape(str(v))+'</td>' for v in [row['mode'],row['system_status'],row['content_correct_complete'],row['citation_bound_complete'],row['context_retrieval_sufficient'],', '.join(row['error_tags'])])+'</tr>'
        body+='</table>'
        for row in rr:
            body+='<details><summary>'+escape(row['mode']+' — '+row['run_id'])+'</summary>'
            for claim in row['claims_review']:
                body+='<p><b>'+escape(claim['claim_id']+' / '+claim['cited_chunk_support'])+'</b> '+escape(claim['text'])+'</p><p>'+escape(claim['rationale'])+'</p>'
                for cid in claim['evidence_ids']:
                    e=sources[cid]
                    body+='<details><summary>'+escape(cid+' / '+e['source_version'])+'</summary><a href="'+escape(e['url'],quote=True)+'">Nguồn gốc</a><pre>'+escape(e['text'])+'</pre></details>'
            body+='</details>'
        body+='</details>'
    (OUT/'answer_review.html').write_text(html_page('Rà soát đáp án gốc A/B/C — 28/11/2026',body),encoding='utf-8')
    manifest=dict(created_at=stamp,kind='manual_codex_review_not_independent_human_score',human_reviewed=False,
        records=108,questions=36,cited_sources=43,provider_calls=0,source_runs_sha256=file_hash(RUNS),annotations_sha256=file_hash(ANNOTATIONS),
        review_builder_sha256=file_hash(ROOT/'scripts/audit/review_saved_version_differences.py'),
        protected_sources=protected,protected_sources_unchanged=all(file_hash(archived_path(p))==h for p,h in protected.items()),
        artifacts={name:file_hash(OUT/name) for name in ['source_reviews.jsonl','cited_sources.jsonl','reference_sections_not_original_context.jsonl','answer_review.html']},
        official_reviews_unchanged=True,formal_metrics_unchanged=True)
    write_json(OUT/'review_manifest.json',manifest)
    print('Reviewed',len(reviews),'records /',len(sources),'cited source chunks; no model calls.')


def matrix():
    questions,records,by_q=inputs()
    manifest=read_json(OUT/'review_manifest.json')
    assert file_hash(RUNS)==manifest['source_runs_sha256'] and file_hash(ANNOTATIONS)==manifest['annotations_sha256']
    assert file_hash(ROOT/'scripts/audit/review_saved_version_differences.py')==manifest['review_builder_sha256']
    assert all(file_hash(OUT/p)==h for p,h in manifest['artifacts'].items())
    reviews=read_jsonl(OUT/'source_reviews.jsonl'); by_run={r['run_id']:r for r in reviews}
    metrics={}
    for split in ['all','dev','test']:
        metrics[split]={}
        for mode in 'ABC':
            rows=[r for r in reviews if r['mode']==mode and (split=='all' or r['split']==split)]
            answered=[r for r in rows if r['system_status']=='answer']
            metrics[split][mode]=dict(questions=len(rows),answered=len(answered),content_correct_complete=sum(r['task_success'] for r in rows),
                citation_bound_complete=sum(r['grounded_task_success'] for r in rows),
                incorrect_or_incomplete_answers=sum(not r['content_correct_complete'] for r in answered),
                correct_content_but_incomplete_citations=sum(r['grade']=='G' for r in rows),
                justified_refusals=sum(r['grade'] in ['R','J'] for r in rows),unjustified_refusals=sum(r['grade'] in ['F','V'] for r in rows))
    pairs=[]; citation_pairs=[]
    for c in [r for r in records if r['mode']=='C']:
        b=next(r for r in records if r['run_id']==c['paired_b_run_id'])
        if b['status']!='answer':
            outcome='propagated_B_refusal'
        elif by_run[b['run_id']]['content_correct_complete']:
            outcome='kept_correct_B' if c['status']=='answer' else 'blocked_correct_B'
        else:
            outcome='kept_incorrect_or_incomplete_B' if c['status']=='answer' else 'blocked_incorrect_or_incomplete_B'
        pairs.append(dict(question_id=c['question_id'],b_run_id=b['run_id'],c_run_id=c['run_id'],outcome=outcome))
        if b['status']!='answer':
            citation_outcome='propagated_B_refusal'
        elif by_run[b['run_id']]['citation_bound_complete']:
            citation_outcome='kept_fully_supported_B' if c['status']=='answer' else 'blocked_fully_supported_B'
        else:
            citation_outcome='kept_B_without_complete_cited_proof' if c['status']=='answer' else 'blocked_B_without_complete_cited_proof'
        citation_pairs.append(dict(question_id=c['question_id'],outcome=citation_outcome))
    taxonomy=[]
    for tag in sorted({t for r in reviews for t in r['error_tags']}):
        rows=[r for r in reviews if tag in r['error_tags']]
        taxonomy.append(dict(tag=tag,modes={m:sum(r['mode']==m for r in rows) for m in 'ABC'},
            unique_questions=len({r['question_id'] for r in rows}),records=[dict(run_id=r['run_id'],question_id=r['question_id'],mode=r['mode']) for r in rows]))
    priorities=[
        dict(priority='P0',issue='universal_claim_drops_exceptions',evidence=['diff_datetime_date_fromisoformat_compare'],
             next_action='Create source-qualified universal-claim contrasts and check C keeps the with-exceptions qualifier. Do not edit sealed C before its scheduled run.'),
        dict(priority='P1',issue='citation_fragment_missing_continuation',evidence=['diff_sqlite3_threadsafety_311','diff_sqlite3_threadsafety_compare'],
             next_action='Require the claim to cite both the opening and its continuation; content correctness is separate from chunk-bound citation completeness.'),
        dict(priority='P1',issue='missing_scope_or_limit_conclusion',evidence=['diff_datetime_datetime_fromisoformat_310','diff_datetime_datetime_fromisoformat_311'],
             next_action='Retrieve the actual scope/caution opening rather than only examples; verify explicit scope conclusions, not literal gold wording.'),
        dict(priority='P1',issue='citation_does_not_prove_absence',evidence=['diff_enum_StrEnum_compare'],
             next_action='Select the eligible history note already present in A context instead of a DIY example as proof of standard-library absence.')]
    followups=[dict(issue='history_refusal_and_selection',report='results/audits/history_answer_fix_20261127.json',scope='Fixed in targeted development runs, not a replacement score for the original 108.'),
               dict(issue='choice_false_block',report='results/audits/choice_coverage_20261127.json',scope='Targeted fix and remaining compound-claim failure retained.'),
               dict(issue='compound_claim',report='results/audits/proposition_verification_20261127.json',scope='Later proposition-unit regression only.'),
               dict(issue='deprecation_scope',report='results/audits/deprecation_scope_20261127.json',scope='New B/C answers fixed; old comparison completeness control retained.'),
               dict(issue='missing_current_conclusion',report='results/audits/current_behavior_coverage_20261128.json',scope='Live target checks plus distinct offline replay; delayed supplement is not scored as completed.')]
    report=dict(created_at=utc_now(),kind='codex_error_analysis_not_official_accuracy',human_reviewed=False,independent_benchmark=False,
        source_review_sha256=file_hash(OUT/'source_reviews.jsonl'),metrics=metrics,paired_C=dict(Counter(p['outcome'] for p in pairs)),
        paired_rows=pairs,paired_C_by_citation_bound=dict(Counter(p['outcome'] for p in citation_pairs)),
        citation_paired_rows=citation_pairs,taxonomy=taxonomy,priorities=priorities,followup_evidence=followups,
        limitations=['All 108 records are one historical frozen experiment (36 related questions), not 108 independent samples.',
                     'Labels come from automated source checks without independent scoring.',
                     'Content success is correct complete published answers / all gold-answerable questions. Conditional success uses only answered records.',
                     'Citation-bound completeness requires support within the IDs cited by each claim; a linked full section may contain the missing text.',
                     'Error categories overlap, include citation hygiene on otherwise correct answers, and must not be summed into an accuracy denominator.',
                     'Later fixes were not rerun as a new 108-record experiment. Original scores/results and approved historical scores stay unchanged.'])
    write_json(OUT/'error_matrix.json',report)
    body='<p>Chỉ tập gốc 108 bản / 36 câu. Nhãn tự động, chưa có người chấm độc lập. Không gộp kết quả hồi quy sau sửa.</p><h2>Kết quả nội dung và nguồn được dẫn</h2>'
    for split,mm in metrics.items():
        body+='<h3>'+escape(split)+'</h3><table><tr><th>Mode</th><th>Câu hỏi</th><th>Có trả lời</th><th>Nội dung đúng, đủ</th><th>Đủ căn cứ trong ID dẫn</th><th>Từ chối hợp lý theo ngữ cảnh</th><th>Từ chối dù đủ nguồn</th></tr>'
        for mode,row in mm.items():
            body+='<tr>'+''.join('<td>'+escape(str(v))+'</td>' for v in [mode,row['questions'],row['answered'],row['content_correct_complete'],row['citation_bound_complete'],row['justified_refusals'],row['unjustified_refusals']])+'</tr>'
        body+='</table>'
    body+='<h2>C trên đúng bản B — nội dung</h2><pre>'+escape(str(report['paired_C']))+'</pre><h2>C — căn cứ trong ID được dẫn</h2><pre>'+escape(str(report['paired_C_by_citation_bound']))+'</pre><h2>Nhóm lỗi (có thể chồng nhau)</h2><table><tr><th>Nhóm</th><th>A</th><th>B</th><th>C</th><th>Số câu khác nhau</th></tr>'
    for row in taxonomy:
        body+='<tr>'+''.join('<td>'+escape(str(v))+'</td>' for v in [row['tag'],row['modes']['A'],row['modes']['B'],row['modes']['C'],row['unique_questions']])+'</tr>'
    body+='</table><h2>Ưu tiên tiếp theo</h2>'
    for row in priorities:
        body+='<p><b>'+escape(row['priority']+' / '+row['issue'])+'</b>: '+escape(row['next_action'])+'</p>'
    body+='<p><a href="answer_review.html">Xem từng đáp án và nguồn</a></p>'
    for text in report['limitations']: body+='<p><small>'+escape(text)+'</small></p>'
    (OUT/'error_matrix.html').write_text(html_page('Bảng lỗi A/B/C — tập gốc',body),encoding='utf-8')
    assert all(file_hash(archived_path(p))==h for p,h in manifest['protected_sources'].items())
    print(metrics['all']); print('C pairs:',report['paired_C'])


def main():
    global OUT
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage',choices=['review','matrix'])
    parser.add_argument('--out',type=Path,default=OUT)
    args=parser.parse_args()
    OUT=args.out if args.out.is_absolute() else ROOT/args.out
    if args.stage == "review":
        require_archive_inputs(parser, ANNOTATIONS, RUNS, "results/audits/deprecation_scope_20261127.json",
                               "results/audits/current_behavior_supplement_job_20261128.json",
                               CORPUS / "data/corpus/chunks.jsonl", CORPUS / "data/corpus/parents.jsonl")
    else:
        require_archive_inputs(parser, ANNOTATIONS, RUNS, OUT / "review_manifest.json", OUT / "source_reviews.jsonl")
    review() if args.stage=='review' else matrix()


if __name__=='__main__': main()
