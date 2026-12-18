"""Evaluate source coverage on automatically reviewed development questions."""
import argparse
from collections import Counter
from types import SimpleNamespace
from urllib.parse import urlsplit

from scripts.audit.paths import archived_path
from src.core.common import source_path
from src.core.common import ROOT, DataError, digest, file_hash, load_environment, read_json, read_jsonl, utc_now, write_json, write_jsonl
from src.core.evaluation import validate_dataset
from scripts.evaluate.cli import fingerprint, run, read_snapshot

DATA = ROOT / 'data/benchmarks/expanded_20261126'
FROZEN = ROOT / 'results/experiments/frozen/expanded28_20261126'
# Gold is authored from the source text, before any model outputs are observed.
# api, split, question, gold, exact supporting text fragments
SPECS = [
 ('re.fullmatch','dev','hàm chỉ cần khớp một phần hay phải khớp toàn bộ chuỗi; không khớp trả gì?',
  'Phải khớp toàn bộ chuỗi; không khớp trả None.', ['If the whole string matches','Return None']),
 ('json.loads','dev','chấp nhận những kiểu đầu vào nào và JSON không hợp lệ gây ngoại lệ gì?',
  'Nhận str, bytes hoặc bytearray; JSON không hợp lệ gây JSONDecodeError.', ['Deserialize s (a str , bytes or bytearray','a JSONDecodeError will be raised']),
 ('heapq.heapify','dev','tạo heap tại chỗ hay tạo bản sao và có độ phức tạp thời gian nào?',
  'Biến đổi list thành heap tại chỗ, trong thời gian tuyến tính.', ['Transform list x into a heap, in-place, in linear time.']),
 ('pathlib.Path.read_text','dev','trả về bytes hay chuỗi đã giải mã, và có tự đóng file không?',
  'Trả về nội dung đã giải mã dưới dạng str; file được mở rồi đóng.', ['Return the decoded contents','The file is opened and then closed.']),
 ('dataclasses.asdict','test','chuyển cấu trúc lồng nhau thế nào và xử lý các đối tượng khác bằng cách nào?',
  'Đệ quy vào dataclass, dict, list và tuple; đối tượng khác được sao chép bằng copy.deepcopy().', ['lists, and tuples are recursed into.','Other objects are copied with copy.deepcopy()']),
 ('contextlib.suppress','test','bỏ qua ngoại lệ nào trong khối with và tiếp tục thực thi ở đâu?',
  'Bỏ qua các ngoại lệ được chỉ định trong thân with, rồi tiếp tục ở câu lệnh đầu sau with.', ['suppresses any of the specified exceptions','resumes execution with the first statement following']),
 ('shutil.copy2','test','có bảo đảm giữ mọi metadata trên mọi nền tảng và có báo lỗi chỉ vì không giữ được metadata không?',
  'Chỉ cố gắng giữ metadata tùy nền tảng; không gây ngoại lệ chỉ vì không thể bảo toàn metadata.', ['this functionality is not available on all platforms.','cannot preserve file metadata.']),
 ('functools.lru_cache','test','đối số cần có tính chất gì và maxsize=None có giới hạn kích thước cache không?',
  'Đối số phải hashable; maxsize=None tắt LRU và cache có thể tăng không giới hạn.', ['arguments to the function must be hashable','If maxsize is set to None']),
 ('statistics.mean','test','tính loại trung bình nào và dữ liệu rỗng gây ngoại lệ gì?',
  'Tính trung bình cộng; dữ liệu rỗng gây StatisticsError.', ['Return the sample arithmetic mean','If data is empty, StatisticsError will be raised.']),
 ('bisect.bisect_left','test','khi x đã có trong dãy thì vị trí chèn nằm bên nào, và key có được áp dụng cho x không?',
  'Chèn trước các phần tử bằng x; key không được áp dụng cho x.', ['before (to the left of)','key function is not applied to the x value.']),
 ('urllib.parse.urlsplit','test','trả về những thành phần chính nào và có xác thực tính hợp lệ của URL không?',
  'Trả named tuple gồm scheme, netloc, path, query, fragment; không thực hiện xác thực URL.', ['(addressing scheme, network location, path, query, fragment identifier).','urlsplit() does not perform validation.']),
 ('math.isclose','test','NaN có gần chính nó không; inf và -inf được so sánh gần như thế nào?',
  'NaN không gần bất kỳ giá trị nào kể cả NaN; inf và -inf chỉ gần chính chúng.', ['NaN is not considered','considered close to themselves.']),
]


def prepare():
    if DATA.exists() or FROZEN.exists():
        raise DataError('Giữ nguyên bộ đã tạo; dùng mốc mới cho thí nghiệm tiếp theo')
    chunks = read_jsonl(ROOT / 'data/corpus/chunks.jsonl')
    parents = read_jsonl(ROOT / 'data/corpus/parents.jsonl')
    by_id = {c['chunk_id']: c for c in chunks}
    manifest = {r['source_id']: r for r in read_json(ROOT / 'data/corpus/manifest.json')}
    all_rows, source_reviews = [], []
    for api, split, prompt, gold, fragments in SPECS:
        supports, urls = {}, {}
        for version in ('3.10','3.11'):
            p, = [p for p in parents if p['source_version'] == version and urlsplit(p['url']).fragment == api]
            ids = set()
            for fragment in fragments:
                start = p['text'].index(fragment)
                end = start + len(fragment)
                selected = [c for c in chunks if c['parent_id'] == p['parent_id'] and 'parent_start' in c
                            and c['parent_start'] < end and c['parent_end'] > start]
                assert selected
                ids.update(c['chunk_id'] for c in selected)
            supports[version], urls[version] = sorted(ids), p['url']
            source = manifest[p['source_id']]
            assert file_hash(ROOT / source_path(source['local_path'])) == source['sha256']
            source_reviews.append({'api': api, 'version': version, 'url': p['url'], 'source_sha256': source['sha256'],
                'parent_id': p['parent_id'], 'gold_claim': gold, 'checked_fragments': fragments,
                'evidence_ids': supports[version], 'reviewer': 'automated_source_check', 'review_status': 'automated_source_reviewed',
                'human_reviewed': False, 'reviewed_at': utc_now()})
        for suffix, versions in [('310',['3.10']),('311',['3.11']),('compare',['3.10','3.11'])]:
            q = f'Python {versions[0]}: {api} {prompt}' if len(versions)==1 else f'So sánh Python 3.10 và 3.11: với {api}, {prompt} Nêu riêng từng phiên bản.'
            all_rows.append({'question_id': 'expanded_' + api.replace('.','_') + '_' + suffix,
                'question': q, 'requested_versions': versions, 'group_id': 'expanded_' + api, 'split': split,
                'expected_action': 'answer', 'gold_claims': [f'Python {v}: {gold}' for v in versions],
                'acceptable_evidence_sets': [sum([supports[v] for v in versions],[])], 'source_urls': [urls[v] for v in versions],
                'rationale': 'Đối chiếu hai mục tài liệu đúng phiên bản, không suy diễn từ bản mới sang bản cũ.',
                'review_status': 'automated_source_reviewed', 'reviewer': 'automated_source_check', 'reviewed_at': utc_now(), 'human_reviewed': False})
    for i,(q,versions,action) in enumerate([
        ('Hướng dẫn dùng decimal.Decimal', [], 'clarify'),
        ('Python 3.12: cách dùng sqlite3.connect', [], 'out_of_scope'),
        ('So sánh Python 3.10 và 3.12 với os.getenv', [], 'out_of_scope'),
        ('Python 3.10: cách dùng csv.DictReader', ['3.11'], 'clarify')],1):
        all_rows.append({'question_id':f'expanded_policy_{i}', 'question':q,'requested_versions':versions,'group_id':f'expanded_policy_{i}',
            'split':'test','expected_action':action,'gold_claims':[],'acceptable_evidence_sets':[], 'source_urls':[],
            'rationale':'Chính sách đầu vào: cần phiên bản, chỉ hỗ trợ 3.10/3.11 và không nhận yêu cầu mâu thuẫn.',
            'review_status':'automated_source_reviewed','reviewer':'automated_source_check','reviewed_at':utc_now(),'human_reviewed':False})
    dev = [q for q in all_rows if q['split']=='dev']
    test = [q for q in all_rows if q['split']=='test']
    validate_dataset(test, dev, require_review=False, chunks_by_id=by_id)
    for rows in (dev,test):
        assert all(q['expected_action']!='answer' or (q['gold_claims'] and q['acceptable_evidence_sets']) for q in rows)
        write_jsonl(DATA / (rows[0]['split']+'.jsonl'),rows)
    write_json(DATA/'source_reviews.json',source_reviews)
    FROZEN.mkdir(parents=True)
    write_jsonl(FROZEN/'questions.jsonl',test)
    state = fingerprint()
    if not state['model_id']:
        raise DataError('Chưa cấu hình model')
    snapshot = {'created_at':utc_now(),'split':'test','state':state,'fingerprint':digest(state),
        'questions_sha256':file_hash(FROZEN/'questions.jsonl'),'seed':2026,'repeats':1,
        'review_policy':'exploratory_automated_source_reviewed_not_human_gold',
        'dataset_files':{p.relative_to(ROOT).as_posix():file_hash(p) for p in DATA.glob('*')},
        'timing':'Local embedding loaded and warmed up before run; C reuses B; failed calls retained.'}
    snapshot['snapshot_id']=digest(snapshot)
    write_json(FROZEN/'freeze.json',snapshot)
    write_json(DATA/'protocol.json',{'created_at':utc_now(),'dev':len(dev),'test':len(test),'api_groups':len(SPECS),
        'frozen':FROZEN.relative_to(ROOT).as_posix(),'human_reviewed':False,
        'limitations':['Source-authored exploratory questions, not an independent benchmark.',
                       'Several APIs appeared in prior retrieval smoke tests. No ranking/prompt tuning after this freeze.',
                       'The 24 answerable test questions share 8 API groups; they are not 24 independent events.',
                       'Version comparisons test documented common behavior, not changed-version feature detection.']})
    print({'dev':len(dev),'test':len(test),'source_reviews':len(source_reviews),'snapshot_id':snapshot['snapshot_id']},flush=True)


def summary():
    snapshot=read_snapshot(FROZEN/'freeze.json')
    records=read_jsonl(FROZEN/'runs.jsonl')
    questions=read_jsonl(FROZEN/'questions.jsonl')
    expected={(q['question_id'],m) for q in questions for m in 'ABC'}
    assert {(r['question_id'],r['mode']) for r in records}==expected and len(records)==len(expected)
    assert all(r['snapshot_id']==snapshot['snapshot_id'] for r in records)
    by_run={r['run_id']:r for r in records}
    for r in records:
        if r['mode']=='C':
            b=by_run[r['paired_b_run_id']]
            assert r['evidence']==b['evidence'] and r['draft_claims']==b['draft_claims']
    by_q={q['question_id']:q for q in questions}
    modes={}
    for mode in 'ABC':
        rows=[r for r in records if r['mode']==mode]
        answerable=[r for r in rows if by_q[r['question_id']]['expected_action']=='answer']
        modes[mode]={'statuses':dict(Counter(r['status'] for r in rows)),
            'gold_evidence_hits':sum(any(set(ids)<=set(r['retrieved_ids']) for ids in by_q[r['question_id']]['acceptable_evidence_sets']) for r in answerable),
            'answerable_questions':len(answerable),'policy_actions_correct':sum(r['status']==by_q[r['question_id']]['expected_action'] for r in rows if by_q[r['question_id']]['expected_action']!='answer'),
            'answer_accuracy':None,'human_reviewed':False}
    # C usage includes B. Count physical calls once via A+C only.
    usage_calls=sum(r['usage']['calls'] for r in records if r['mode'] in 'AC')
    write_json(ROOT/'results/experiments/expanded28_20261126.json',{'created_at':utc_now(),'snapshot_id':snapshot['snapshot_id'],
        'corpus_version':records[0]['corpus_version'],'questions':len(questions),'records':len(records),'modes':modes,
        'http_calls':usage_calls,'paired_b_c_verified':True,'human_reviewed':False,
        'notice':'Exploratory automated source review. Status and evidence coverage are measured; answer accuracy pending separate scoring.'})
    write_jsonl(ROOT/'results/experiments/expanded28_review_20261126.jsonl',[
        {'run_id':r['run_id'],'question_id':r['question_id'],'mode':r['mode'],'question':r['question'],
         'gold_claims':by_q[r['question_id']]['gold_claims'],'status':r['status'],'answer':r['answer'],
         'claims':r['claims'],'evidence':r['evidence'],'answer_correct':None,
         'review_status':'needs_human_review','human_reviewed':False} for r in records])
    print(modes,flush=True)


def main():
    load_environment()
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=('prepare','run','summary'))
    action=p.parse_args().action
    if action=='run':
        snapshot=read_snapshot(FROZEN/'freeze.json')
        if any(file_hash(archived_path(path))!=h for path,h in snapshot['dataset_files'].items()):
            raise DataError('Bộ câu hỏi/nguồn rà soát đã đổi sau đóng băng')
        run(SimpleNamespace(frozen=str(FROZEN)))
    else:
        {'prepare':prepare,'summary':summary}[action]()


if __name__=='__main__':
    main()
