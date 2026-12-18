"""Prepare source-authored version-difference questions and blank human review forms.

No generation, retrieval tuning, active corpus edits, or history promotion.
"""
import argparse
from collections import Counter
import re
from pathlib import Path
from urllib.parse import urlsplit

from src.core.common import source_path
from src.core.common import (ROOT, DataError, digest, file_hash, read_json, read_jsonl,
                        utc_now, write_json, write_jsonl)
from src.core.evaluation import validate_dataset


DEFAULT_OUT = ROOT / "data/benchmarks/version_differences_20261127"
QUESTION_IDENTITY_FIELDS = ("question_id", "event_id", "split", "question", "proposed_current_action",
    "reference_claims", "required_history_candidate_ids", "source_urls", "current_evidence_sets",
    "proposed_evidence_set_after_history_review", "scope_caution")


def event(api, family, split, question, old, new, fragments, *, added=False, history_old=False, caveat=""):
    return dict(api=api, family=family, split=split, prompt=question, old=old, new=new,
                fragments=fragments, added=added, history_old=history_old or added, caveat=caveat)


SPECS = [
    event("asyncio.wait", "asyncio", "dev",
        "có cho truyền trực tiếp coroutine object vào aws không, và trạng thái hỗ trợ là gì?",
        ["Vẫn nhận coroutine object và tự lập lịch thành Task; cách truyền trực tiếp này đã bị deprecated."],
        ["Cấm truyền trực tiếp coroutine object vào asyncio.wait; truyền Future hoặc Task."],
        {"3.10": ["Deprecated since version 3.8: If any awaitable in aws is a coroutine, it is automatically\nscheduled as a Task.",
                  "Passing coroutines objects to wait() directly is deprecated"],
         "3.11": ["Run Future and Task instances", "Changed in version 3.11: Passing coroutine objects to wait() directly is forbidden."]},
        caveat="Không đồng nhất deprecated ở 3.10 với đã bị cấm. Ghi chú lịch sử chỉ chứng minh mốc thay đổi, không thay mọi điều kiện sử dụng wait."),
    event("asyncio.wait_for", "asyncio", "dev",
        "khi hết timeout, tài liệu nêu tên ngoại lệ nào và xử lý task đang chờ ra sao?",
        ["Hủy task đang chờ và gây asyncio.TimeoutError khi hết timeout."],
        ["Hủy task đang chờ và gây TimeoutError khi hết timeout; tên ngoại lệ được tài liệu đổi từ asyncio.TimeoutError."],
        {"3.10": ["If a timeout occurs, it cancels the task and raises asyncio.TimeoutError ."],
         "3.11": ["If a timeout occurs, it cancels the task and raises TimeoutError .", "Changed in version 3.11: Raises TimeoutError instead of asyncio.TimeoutError ."]},
        caveat="Không chấm sai chỉ vì đáp án nói asyncio.TimeoutError ở 3.11 vẫn là bí danh tương thích, nếu nêu rõ TimeoutError. Ghi chú đổi ngoại lệ không chứng minh cơ chế hủy task; ý này cần nguồn thường đúng bản."),
    event("random.sample", "random", "dev",
        "còn nhận population là set trực tiếp không, hay bắt buộc phải là sequence?",
        ["Vẫn nhận set trực tiếp nhưng cách dùng set đã bị deprecated; nên chuyển thành list hoặc tuple."],
        ["population phải là sequence; không còn tự chuyển set thành list."],
        {"3.10": ["population sequence\nor set.", "Deprecated since version 3.9: In the future, the population must be a sequence.",
                  "The set must first be converted\nto a list or tuple"],
         "3.11": ["Changed in version 3.11: The population must be a sequence.  Automatic conversion of sets\nto lists is no longer supported."]},
        caveat="Không suy luận rằng mọi iterable đều được nhận. Không dùng thay đổi này để gán ValueError hoặc loại lỗi cụ thể nếu nguồn được cấp chưa chứng minh."),
    event("random.shuffle", "random", "dev",
        "còn có thể truyền hàm tạo số ngẫu nhiên qua tham số random tùy chọn không?",
        ["Có tham số random tùy chọn nhận hàm không đối số trả float trong [0.0, 1.0); tham số này đã bị deprecated."],
        ["Tham số random tùy chọn đã bị loại bỏ trong Python 3.11."],
        {"3.10": ["The optional argument random is a 0-argument function returning a random\nfloat in [0.0, 1.0)",
                  "Deprecated since version 3.9, will be removed in version 3.11: The optional parameter random ."],
         "3.11": ["Changed in version 3.11: Removed the optional parameter random ."]},
        caveat="Phân biệt tham số random của shuffle với module random và các cách tạo instance Random; không khẳng định cả module bị loại bỏ."),
    event("datetime.date.fromisoformat", "datetime", "test",
        "chỉ nhận dạng YYYY-MM-DD hay còn nhận chuỗi ngày dạng cơ bản như '20191204'?",
        ["Chỉ hỗ trợ định dạng YYYY-MM-DD; dạng cơ bản '20191204' không thuộc định dạng được hỗ trợ."],
        ["Đã mở rộng phạm vi ISO 8601; nhận '20191204' và trả date(2019, 12, 4)."],
        {"3.10": ["It only supports the format YYYY-MM-DD ."],
         "3.11": ["date.fromisoformat('20191204')\ndatetime.date(2019, 12, 4)",
                  "Changed in version 3.11: Previously, this method only supported the format YYYY-MM-DD ."]},
        caveat="Không nói hỗ trợ mọi dạng ISO 8601: 3.11 vẫn có ngoại lệ như ngày độ chính xác giảm, năm mở rộng và ordinal date."),
    event("datetime.datetime.fromisoformat", "datetime", "test",
        "có còn bị giới hạn ở định dạng do date.isoformat hoặc datetime.isoformat xuất ra không? Nêu phạm vi hỗ trợ.",
        ["Chỉ hỗ trợ các định dạng do date.isoformat() và datetime.isoformat() xuất ra; không phải bộ phân tích ISO 8601 tùy ý."],
        ["Không còn chỉ giới hạn ở đầu ra isoformat(); nhận phạm vi ISO 8601 rộng hơn nhưng vẫn có các ngoại lệ được tài liệu liệt kê."],
        {"3.10": ["formats emitted by date.isoformat() and datetime.isoformat() .", "This does not support parsing arbitrary ISO 8601 strings"],
         "3.11": ["Return a datetime corresponding to a date_string in any valid\nISO 8601 format, with the following exceptions:",
                  "Changed in version 3.11: Previously, this method only supported formats that could be emitted by date.isoformat() or datetime.isoformat() ."]},
        caveat="Không biến mở rộng phạm vi thành hỗ trợ toàn bộ ISO 8601. Không gán cùng một quy tắc cho date.fromisoformat nếu chưa dẫn nguồn của date."),
    event("sqlite3.threadsafety", "sqlite3", "test",
        "được đặt cứng bằng 1 hay được xác định theo cấu hình của thư viện SQLite?",
        ["Giá trị được đặt cứng bằng 1 theo tài liệu Python 3.10."],
        ["Giá trị được xác định động theo chế độ threading mặc định khi thư viện SQLite nền được biên dịch; không còn đặt cứng bằng 1."],
        {"3.10": ["Currently hard-coded to 1"],
         "3.11": ["This attribute is set based on\nthe default threading mode the\nunderlying SQLite library is compiled with.",
                  "Changed in version 3.11: Set threadsafety dynamically instead of hard-coding it to 1 ."]},
        caveat="Không đoán giá trị trên máy người dùng là 3; không đồng nhất DB-API threadsafety với SQLITE_THREADSAFE hoặc check_same_thread."),
    event("math.pow", "math", "test",
        "hai trường hợp math.pow(0.0, -math.inf) và math.pow(-0.0, -math.inf) trả gì hay gây lỗi gì?",
        ["Cả hai trường hợp gây ValueError trong Python 3.10."],
        ["Cả hai trường hợp trả inf thay vì gây ValueError từ Python 3.11."],
        {"3.10": [], "3.11": ["Changed in version 3.11: The special cases pow(0.0, -inf) and pow(-0.0, -inf) were\nchanged to return inf instead of raising ValueError ,\nfor consistency with IEEE 754."]},
        history_old=True,
        caveat="Mô tả 3.10 không nêu riêng hai trường hợp này. Không lấy điều kiện cả hai đối số hữu hạn để chứng minh trường hợp số mũ -inf; kết luận cũ dựa vào ghi chú lịch sử 3.11 đã được duyệt."),
    event("enum.StrEnum", "enum", "test",
        "đã có sẵn trong module enum của thư viện chuẩn chưa? Nếu có, thành viên có quan hệ gì với str?",
        ["Chưa có enum.StrEnum trong thư viện chuẩn Python 3.10; được bổ sung ở 3.11."],
        ["Có enum.StrEnum từ Python 3.11; thành viên cũng là chuỗi và dùng được ở phần lớn nơi dùng str."],
        {"3.10": [], "3.11": ["StrEnum is the same as Enum , but its members are also strings and can be used\nin most of the same places that a string can be used.", "New in version 3.11."]},
        added=True, caveat="Không suy ra Python 3.10 không thể tự xây enum kết hợp str. StrEnum không tương đương exact str ở mọi vị trí kiểm tra type(x) == str."),
    event("contextlib.chdir", "contextlib", "test",
        "đã có sẵn trong thư viện chuẩn chưa? Nếu có, thư mục làm việc được xử lý khi vào và ra context thế nào?",
        ["Chưa có contextlib.chdir trong thư viện chuẩn Python 3.10; được bổ sung ở 3.11."],
        ["Có contextlib.chdir từ Python 3.11; đổi thư mục làm việc khi vào context và khôi phục thư mục cũ khi thoát."],
        {"3.10": [], "3.11": ["it changes the current\nworking directory upon entering and restores the old one on exit.", "New in version 3.11."]},
        added=True, caveat="Ghi chú New chỉ chứng minh mốc có mặt. Cách đổi/khôi phục thư mục cần mô tả thường 3.11; không nói context manager này an toàn cho mọi luồng/async."),
    event("typing.Self", "typing", "test",
        "đã có sẵn trong module typing của thư viện chuẩn chưa? Nếu có, kiểu này biểu diễn điều gì?",
        ["Chưa có typing.Self trong thư viện chuẩn Python 3.10; được bổ sung ở 3.11."],
        ["Có typing.Self từ Python 3.11; là kiểu đặc biệt biểu diễn lớp đang bao chứa."],
        {"3.10": [], "3.11": ["Special type to represent the current enclosed class.", "New in version 3.11."]},
        added=True, caveat="Chỉ hỏi module typing của thư viện chuẩn; không phủ nhận typing_extensions có thể cung cấp backport. Không khẳng định runtime tự kiểm tra kiểu."),
    event("math.cbrt", "math", "test",
        "đã có sẵn trong module math của thư viện chuẩn chưa? Nếu có, hàm tính gì?",
        ["Chưa có math.cbrt trong thư viện chuẩn Python 3.10; được bổ sung ở 3.11."],
        ["Có math.cbrt từ Python 3.11; trả căn bậc ba của x."],
        {"3.10": [], "3.11": ["Return the cube root of x .", "New in version 3.11."]},
        added=True, caveat="Không suy ra Python 3.10 không thể tính căn bậc ba bằng cách khác. Ghi chú New không chứng minh các tính chất số học chưa được nêu trong nguồn."),
]


def historical_scope(spec):
    api = spec["api"]
    if spec["added"]:
        return {"3.10": [f"{api} chưa có trong thư viện chuẩn Python 3.10."],
                "3.11": [f"{api} được bổ sung trong Python 3.11."]}
    facts = {
        "asyncio.wait": "Mốc cấm truyền trực tiếp coroutine object vào wait là Python 3.11.",
        "asyncio.wait_for": "Python 3.11 đổi ngoại lệ timeout từ asyncio.TimeoutError thành TimeoutError.",
        "random.sample": "Python 3.11 yêu cầu population là sequence và bỏ việc tự chuyển set thành list.",
        "random.shuffle": "Tham số random tùy chọn bị loại bỏ trong Python 3.11.",
        "datetime.date.fromisoformat": "Trước thay đổi ở 3.11, chỉ hỗ trợ YYYY-MM-DD; từ 3.11 không còn chỉ giới hạn ở dạng đó.",
        "datetime.datetime.fromisoformat": "Trước thay đổi ở 3.11, chỉ hỗ trợ dạng do date.isoformat và datetime.isoformat xuất ra; từ 3.11 không còn chỉ giới hạn ở các dạng đó.",
        "sqlite3.threadsafety": "Python 3.11 chuyển sang xác định threadsafety động thay cho đặt cứng bằng 1.",
    }
    if api == "math.pow":
        return {"3.10": spec["old"], "3.11": spec["new"]}
    return {v: [facts[api]] for v in ("3.10", "3.11")}


def locate(parent, fragment, chunks):
    start = parent["text"].find(fragment)
    if start < 0 or parent["text"].find(fragment, start + 1) >= 0:
        raise DataError("Đoạn trích thiếu hoặc không duy nhất: " + parent["url"] + " / " + fragment)
    end = start + len(fragment)
    selected = sorted((c for c in chunks if c.get("parent_id") == parent["parent_id"]
        and c.get("parent_start") is not None and c["parent_start"] < end and c["parent_end"] > start),
        key=lambda c: c["parent_start"])
    cursor = start
    for c in selected:
        if c["parent_start"] > cursor or not c["text"].endswith(parent["text"][c["parent_start"]:c["parent_end"]]):
            raise DataError("Mapping parent không giữ nguyên trích đoạn")
        cursor = max(cursor, c["parent_end"])
    if cursor < end:
        raise DataError("Chưa đủ chunk cho trích đoạn")
    return {"parent_id": parent["parent_id"], "start": start, "end": end, "text": fragment,
            "evidence_ids": [c["chunk_id"] for c in selected]}


def protected_files(root):
    paths = [root / "data/corpus" / name for name in ("chunks.jsonl", "parents.jsonl", "manifest.json", "history_candidates.jsonl",
        "history_reviews.json", "chunk_meta.json", "index/meta.json", "index/vectors.npy", "index/api_symbols.json")]
    paths += [root / "data/benchmarks" / name for name in ("dev.jsonl", "test.jsonl")]
    paths += list((root / "data/benchmarks/expanded_20261126").glob("*"))
    paths += list((root / "results/experiments/frozen").rglob("*"))
    return {p.relative_to(root).as_posix(): file_hash(p) for p in paths if p.is_file()}


def prepare(root, out):
    root, out = Path(root), Path(out)
    if out.exists():
        raise DataError("Thư mục đã tồn tại; không ghi đè bộ câu hỏi/phiếu duyệt")
    before = protected_files(root)
    parents = read_jsonl(root / "data/corpus/parents.jsonl")
    chunks = read_jsonl(root / "data/corpus/chunks.jsonl")
    if any(c["evidence_role"] == "history_note" for c in chunks) or read_json(root / "data/corpus/history_reviews.json"):
        raise DataError("Bộ đề này được thiết kế cho snapshot chưa công bố history_note; dùng snapshot gốc để tái tạo")
    by_id = {c["chunk_id"]: c for c in chunks}
    candidates = read_jsonl(root / "data/corpus/history_candidates.jsonl")
    manifest = {s["source_id"]: s for s in read_json(root / "data/corpus/manifest.json")}
    old_questions = []
    for path in ("data/benchmarks/dev.jsonl", "data/benchmarks/test.jsonl", "data/benchmarks/expanded_20261126/dev.jsonl", "data/benchmarks/expanded_20261126/test.jsonl"):
        if (root / path).exists():
            old_questions += read_jsonl(root / path)
    rows, references, source_reviews, history_forms, question_forms = [], [], [], [], []
    stamp = utc_now()
    for spec in SPECS:
        api = spec["api"]
        pp = {v: next((p for p in parents if p["source_version"] == v and urlsplit(p["url"]).fragment == api), None)
              for v in ("3.10", "3.11")}
        note_matches = [c for c in candidates if c["source_version"] == "3.11" and urlsplit(c["url"]).fragment == api
            and ("New in version 3.11." if spec["added"] else "Changed in version 3.11:") in c["text"]]
        if len(note_matches) != 1:
            raise DataError("Ghi chú lịch sử không duy nhất: " + api)
        note = note_matches[0]
        selected, citations = {}, {}
        for version in ("3.10", "3.11"):
            p = pp[version]
            spans = [locate(p, fragment, chunks) for fragment in spec["fragments"][version]]
            selected[version] = sorted({cid for span in spans for cid in span["evidence_ids"]})
            # A missing old anchor is recorded as a check, never used as proof
            # that the API was absent. The explicit New note carries that claim.
            source = manifest[p["source_id"]] if p else next(s for s in manifest.values()
                if s["source_version"] == version and urlsplit(s["final_url"]).path.rsplit("/", 1)[-1]
                   == urlsplit(pp["3.11"]["url"]).path.rsplit("/", 1)[-1])
            if file_hash(root / source_path(source["local_path"])) != source["sha256"]:
                raise DataError("Nguồn HTML đã đổi: " + api)
            citations[version] = p["url"] if p else source["final_url"]
            source_reviews.append({"api": api, "version": version, "url": citations[version],
                "local_path": source["local_path"], "source_sha256": source["sha256"],
                "anchor_present": p is not None, "spans": spans, "ordinary_evidence_ids": selected[version],
                "absence_inferred_from_missing_anchor": False, "checked_by": "automated_source_check", "checked_at": stamp,
                "human_reviewed": False})
        if note["source_sha256"] != manifest[note["source_id"]]["sha256"]:
            raise DataError("Ghi chú lịch sử không khớp nguồn")
        context_urls = []
        if api == "asyncio.wait_for":
            alias = next(p for p in parents if p["source_version"] == "3.11" and urlsplit(p["url"]).fragment == "asyncio.TimeoutError")
            source = manifest[alias["source_id"]]
            span = locate(alias, "Changed in version 3.11: This class was made an alias of TimeoutError .", chunks)
            if file_hash(root / source_path(source["local_path"])) != source["sha256"]:
                raise DataError("Nguồn bí danh ngoại lệ đã đổi")
            source_reviews.append({"api": api, "context_api": "asyncio.TimeoutError", "version": "3.11",
                "role": "review_context_for_equivalent_alias_wording", "url": alias["url"],
                "local_path": source["local_path"], "source_sha256": source["sha256"], "spans": [span],
                "ordinary_evidence_ids": span["evidence_ids"], "checked_by": "automated_source_check", "checked_at": stamp, "human_reviewed": False})
            context_urls = [alias["url"]]
        # The complete note is already an ordinary chunk in this corpus.
        note_ids = [c["chunk_id"] for c in chunks if c["source_id"] == note["source_id"]
                    and c.get("atomic_version_note") is True and c["text"] == note["text"]]
        if len(note_ids) != 1:
            raise DataError("Không có note chunk nguyên vẹn: " + api)
        history_forms.append({**note, "history_targets": [], "review_status": "needs_human_review",
            "reviewer": "", "reviewed_at": "", "human_reviewed": False, "decision": None,
            "proposed_history_targets": ["3.10", "3.11"], "event_api": api,
            "ordinary_note_id": note_ids[0], "proposed_scope": historical_scope(spec),
            "scope_caution": spec["caveat"], "source_checked_by": "automated_source_check", "source_checked_at": stamp,
            "review_notes": ""})
        previous = [q["question_id"] for q in old_questions
                    if re.search(r"(?<![\w.])" + re.escape(api) + r"(?![\w.])", q["question"])]
        for suffix, versions in (("310", ["3.10"]), ("311", ["3.11"]), ("compare", ["3.10", "3.11"])):
            question = (f"Python {versions[0]}: {api} {spec['prompt']}" if len(versions) == 1 else
                        f"So sánh Python 3.10 và 3.11: {api} {spec['prompt']} Nêu riêng từng phiên bản.")
            qid = "diff_" + api.replace(".", "_") + "_" + suffix
            needs_history = "3.10" in versions and spec["history_old"]
            facts = [f"Python {v}: {claim}" for v in versions for claim in spec["old" if v == "3.10" else "new"]]
            evidence = sorted({cid for v in versions for cid in selected[v]})
            reason = ("Nguồn thường 3.10 chưa đủ cho kết luận lịch sử; ghi chú 3.11 chưa được duyệt để áp dụng cho 3.10."
                      if needs_history else "Có đoạn mô tả hoặc ghi chú thường đúng phiên bản chứng minh các ý yêu cầu.")
            row = {"question_id": qid, "question": question, "requested_versions": versions,
                "group_id": "version_family_" + spec["family"], "event_id": api, "split": spec["split"],
                "expected_action": "insufficient_evidence" if needs_history else "answer",
                "gold_claims": [] if needs_history else facts,
                "acceptable_evidence_sets": [] if needs_history else [evidence],
                "source_urls": list(dict.fromkeys(citations[v] for v in versions)), "rationale": reason,
                "review_status": "automated_source_reviewed", "reviewer": "automated_source_check", "reviewed_at": stamp,
                "human_reviewed": False, "history_dependent": needs_history,
                "prior_question_ids": previous, "independent_benchmark": False}
            proposed = set(evidence)
            if needs_history:
                proposed.add(note["candidate_id"])
            reference = {"question_id": qid, "question": question, "requested_versions": versions,
                "reference_claims": facts, "current_expected_action": row["expected_action"],
                "proposed_action_after_history_review": "answer",
                "required_history_candidate_ids": [note["candidate_id"]] if needs_history else [],
                "proposed_evidence_set_after_history_review": sorted(proposed),
                "source_urls": list(dict.fromkeys(row["source_urls"] + [note["url"]])),
                "review_context_urls": context_urls if "3.11" in versions else [],
                "scope_caution": spec["caveat"], "human_reviewed": False,
                "ready_for_evaluation_after_history_review": False}
            rows.append(row)
            references.append(reference)
            question_forms.append({"question_id": qid, "event_id": api, "split": spec["split"],
                "question": question, "proposed_current_action": row["expected_action"],
                "reference_claims": facts, "required_history_candidate_ids": reference["required_history_candidate_ids"],
                "source_urls": reference["source_urls"], "current_evidence_sets": row["acceptable_evidence_sets"],
                "proposed_evidence_set_after_history_review": reference["proposed_evidence_set_after_history_review"],
                "scope_caution": spec["caveat"],
                "decision": None, "source_checked": None, "answer_complete": None,
                "version_scope_correct": None, "current_action_correct": None,
                "corrections": "", "review_status": "needs_human_review", "human_reviewed": False,
                "reviewer": "", "reviewed_at": ""})
    for split in ("dev", "test"):
        validate_dataset([r for r in rows if r["split"] == split], [r for r in rows if r["split"] != split],
                         require_review=False, chunks_by_id=by_id)
    if protected_files(root) != before:
        raise DataError("Dữ liệu nguồn đã đổi trong lúc chuẩn bị")
    out.mkdir(parents=True)
    for split in ("dev", "test"):
        write_jsonl(out / (split + ".jsonl"), [r for r in rows if r["split"] == split])
    write_jsonl(out / "references.jsonl", references)
    write_jsonl(out / "question_reviews.jsonl", question_forms)
    write_json(out / "history_reviews.json", history_forms)
    write_json(out / "source_reviews.json", source_reviews)
    write_json(out / "protocol.json", {"created_at": stamp, "kind": "source_authored_version_differences_draft",
        "human_reviewed": False, "model_outputs_observed": False, "retrieval_tuned": False,
        "events": len(SPECS), "families": len({s["family"] for s in SPECS}),
        "splits": dict(Counter(r["split"] for r in rows)), "current_actions": dict(Counter(r["expected_action"] for r in rows)),
        "conditional_history_answers": sum(r["history_dependent"] for r in rows),
        "selected_history_notes": len(history_forms), "history_promoted": 0,
        "required_history_notes": len({cid for r in references for cid in r["required_history_candidate_ids"]}),
        "corpus_version": read_json(root / "data/corpus/index/meta.json")["corpus_version"],
        "label_policy": "Current corpus labels obey eligibility; reference answers after scoped history approval are separate proposals.",
        "split_policy": "Whole module families remain in one split. Asyncio and random are dev due to prior exposure.",
        "limitations": ["Automated checks of sources and proposed answers; no independent human gold yet.",
            "The 36 questions are three formulations of 12 events, not 36 independent changes.",
            "Some APIs and entire source modules appeared in earlier questions or retrieval checks.",
            "A missing API anchor never proves absence; explicit New/Changed notes require scoped human review for cross-version use.",
            "No A/B/C runs or accuracy scores were produced, and no active history or old gold was modified."],
        "unchanged_files": before})
    render_review(out, rows, references, source_reviews, history_forms)
    immutable = [p for p in out.iterdir() if p.is_file() and p.name not in ("question_reviews.jsonl", "history_reviews.json")]
    write_json(out / "integrity.json", {"immutable_files": {p.name: file_hash(p) for p in immutable},
        "editable_review_files": ["question_reviews.jsonl", "history_reviews.json"],
        "question_review_identities": {f["question_id"]: digest({k: f[k] for k in QUESTION_IDENTITY_FIELDS})
            for f in question_forms},
        "history_candidate_identities": {h["candidate_id"]: digest({k: h[k] for k in
            ("text", "url", "source_id", "source_version", "source_sha256")}) for h in history_forms}})
    return validate(root, out)


def render_review(out, rows, references, sources, histories):
    by_q = {r["question_id"]: r for r in references}
    counts = Counter(r["split"] for r in rows)
    actions = Counter(r["expected_action"] for r in rows)
    needed = {cid for r in references for cid in r["required_history_candidate_ids"]}
    lines = ["# Phiếu duyệt câu hỏi khác biệt Python 3.10 và 3.11", "",
        f"Bản đề xuất gồm {len(rows)} câu về {len(SPECS)} sự kiện thay đổi, chia {counts['dev']} dev và {counts['test']} test theo cả họ module. "
        "Người duyệt kiểm tra từng ý, phạm vi phiên bản và nguồn; quyết định trong phiếu JSON mới là dữ liệu duyệt.", "",
        "Chưa chạy A/B/C trên bộ này và chưa có gold được người duyệt xác nhận. Một số API, đặc biệt asyncio, "
        "đã xuất hiện trong thí nghiệm trước; không xem bộ này là benchmark độc lập. Các biến thể của cùng sự kiện không phải mẫu độc lập.", "",
        "## Cách duyệt", "",
        "1. Mở nguồn ở từng phiên bản. Kiểm tra các khoảng văn bản và ID trong source_reviews.json.",
        "2. Điền question_reviews.jsonl: decision = approve hoặc revise/reject; bốn trường kiểm tra nguồn, đủ ý, "
        "phạm vi phiên bản và hành động hiện tại; ghi tên, ngày thật và corrections khi cần.",
        "3. Với history_reviews.json, chỉ approve ghi chú đã kiểm tra chủ thể và mốc thay đổi; chọn history_targets "
        "trong các bản đã kiểm tra. Để trống khi chưa duyệt. Không sao chép mù proposed_scope thành phạm vi được phép.",
        "4. Sau duyệt, cập nhật nhãn trên một bản dữ liệu mới rồi mới đóng băng và chạy A/B/C. "
        "Các reference sau duyệt lịch sử ở đây chưa phải gold sẵn chạy. Lệnh validate --require-review "
        f"kiểm tra đủ {len(rows)} phiếu câu hỏi và {len(needed)} ghi chú bắt buộc; {len(histories) - len(needed)} ghi chú còn lại là nguồn lịch sử thay thế tùy chọn.", "",
        "Khi duyệt thật, đặt review_status = human_reviewed, human_reviewed = true, ghi reviewer và reviewed_at "
        "(ngày thực tế theo ISO 8601). Các trường source_checked, answer_complete, version_scope_correct, current_action_correct "
        "trong phiếu câu hỏi đều cần true. Nếu còn ý phải sửa, chọn revise và ghi corrections; chưa đổi trạng thái thành đã duyệt.", "",
        f"Cấu hình hiện tại chưa có history_note được duyệt. Có {actions['answer']} câu đủ nguồn thường và {actions['insufficient_evidence']} câu cần từ chối "
        f"do thiếu nguồn lịch sử hợp lệ. Sau khi duyệt đúng {len(needed)} ghi chú cần thiết, "
        f"cả {len(rows)} câu mới có thể có nhãn answer trong một snapshot mới. Không đổi nhãn theo đầu ra Gemini.", "",
        "Lưu ý: việc thiếu anchor 3.10 không chứng minh API chưa có. Kết luận chưa có ở 3.10 dựa vào "
        "ghi chú New in version 3.11 với đúng chủ thể. math.pow cũng cần ghi chú ghi rõ hành vi trước đó, "
        "vì điều kiện đối số hữu hạn của mô tả 3.10 không áp dụng cho -inf.", "",
        "## Danh mục sự kiện", "", "| API | Split | Python 3.10 | Python 3.11 |", "|---|---|---|---|"]
    for s in SPECS:
        lines.append("| " + " | ".join((s["api"], s["split"], " ".join(s["old"]), " ".join(s["new"]))) + " |")
    lines += ["", "## Câu hỏi và đáp án đề xuất", ""]
    for row in rows:
        ref = by_q[row["question_id"]]
        lines += ["### " + row["question_id"], "", row["question"], "",
            f"Split: {row['split']}. Nhãn theo corpus hiện tại: `{row['expected_action']}`.", ""]
        lines += ["- " + fact for fact in ref["reference_claims"]]
        lines += ["", "Nguồn: " + " · ".join(f"[Tài liệu {i + 1}]({url})" for i, url in enumerate(ref["source_urls"])), "",
            "Bộ ID hiện tại: " + (", ".join(row["acceptable_evidence_sets"][0]) if row["acceptable_evidence_sets"] else "Chưa có bộ đủ điều kiện cho mọi bản được hỏi.")]
        if ref["review_context_urls"]:
            lines += ["", "Nguồn bổ sung để phân xử cách diễn đạt tương đương: " + " · ".join(f"[Bí danh ngoại lệ]({url})" for url in ref["review_context_urls"]) + "."]
        if ref["required_history_candidate_ids"]:
            lines += ["", "Ghi chú cần duyệt: " + ", ".join(ref["required_history_candidate_ids"]) + "."]
        lines += ["", "Điểm cần kiểm tra: " + ref["scope_caution"], "", "Quyết định: ___  Người duyệt: ___  Ngày: ___  Ý cần sửa: ___", ""]
    lines += ["## Ghi chú lịch sử cần duyệt", ""]
    for h in histories:
        lines += ["### " + h["event_api"], "", "Candidate: `" + h["candidate_id"] + "`. " + "[Mở nguồn](" + h["url"] + ").", "",
            "```text", h["text"], "```", "", "Phạm vi cần kiểm tra: " + h["scope_caution"], "",
            "Nhận định lịch sử đề xuất: " + " ".join(dict.fromkeys(f for facts in h["proposed_scope"].values() for f in facts)), "",
            "Quyết định: ___  history_targets: ___  Người duyệt: ___  Ngày: ___", ""]
    lines += ["## Hồ sơ nguồn", "",
        "source_reviews.json ghi hash HTML, parent, khoảng ký tự và chunk ID cho từng phiên bản. "
        "references.jsonl giữ đáp án sự kiện, kể cả khi nhãn theo corpus hiện tại là thiếu bằng chứng. "
        "integrity.json ràng buộc bộ đề; hai phiếu JSON được để riêng để người duyệt chỉnh sửa.", ""]
    (out / "REVIEW.md").write_text("\n".join(lines), encoding="utf-8")


def validate(root, out, require_review=False):
    root, out = Path(root), Path(out)
    integrity = read_json(out / "integrity.json")
    if any(file_hash(out / p) != h for p, h in integrity["immutable_files"].items()):
        raise DataError("Bộ đề hoặc nguồn đã đổi sau chuẩn bị; dùng bản mới")
    protocol = read_json(out / "protocol.json")
    if any(file_hash(root / p) != h for p, h in protocol["unchanged_files"].items()):
        raise DataError("Snapshot corpus/gold/frozen đã đổi")
    rows = read_jsonl(out / "dev.jsonl") + read_jsonl(out / "test.jsonl")
    by_id = {c["chunk_id"]: c for c in read_jsonl(root / "data/corpus/chunks.jsonl")}
    for split in ("dev", "test"):
        validate_dataset([r for r in rows if r["split"] == split], [r for r in rows if r["split"] != split],
                         require_review=False, chunks_by_id=by_id)
    for source in read_json(out / "source_reviews.json"):
        if file_hash(root / source_path(source["local_path"])) != source["source_sha256"]:
            raise DataError("HTML nguồn của bộ đề đã đổi")
    forms = read_jsonl(out / "question_reviews.jsonl")
    if len(forms) != len(rows) or {f["question_id"] for f in forms} != {r["question_id"] for r in rows}:
        raise DataError("Phiếu câu hỏi thiếu, trùng hoặc thừa câu")
    for f in forms:
        identity = digest({k: f[k] for k in QUESTION_IDENTITY_FIELDS})
        if identity != integrity["question_review_identities"][f["question_id"]]:
            raise DataError("Nội dung câu hỏi đã bị sửa trong phiếu; ghi corrections và tạo bản đề mới")
    histories = read_json(out / "history_reviews.json")
    if len(histories) != len(integrity["history_candidate_identities"]) or {h["candidate_id"] for h in histories} != set(integrity["history_candidate_identities"]):
        raise DataError("Phiếu lịch sử thiếu hoặc trùng candidate")
    for h in histories:
        identity = digest({k: h[k] for k in ("text", "url", "source_id", "source_version", "source_sha256")})
        if identity != integrity["history_candidate_identities"][h["candidate_id"]]:
            raise DataError("Nội dung candidate đã bị sửa trong phiếu")
    pending_questions = [f for f in forms if f["decision"] != "approve"]
    pending_history = [h for h in histories if h["decision"] != "approve"]
    required = {cid for r in read_jsonl(out / "references.jsonl") for cid in r["required_history_candidate_ids"]}
    pending_required = [h for h in pending_history if h["candidate_id"] in required]
    if require_review:
        if pending_questions or pending_required:
            raise DataError("Bộ đề/ghi chú vẫn còn chờ người duyệt")
        for f in forms:
            if (f["review_status"] != "human_reviewed" or f.get("human_reviewed") is not True
                    or not f["reviewer"].strip() or not f["reviewed_at"].strip()
                    or any(f[k] is not True for k in ("source_checked", "answer_complete", "version_scope_correct", "current_action_correct"))):
                raise DataError("Phiếu câu hỏi thiếu kết quả kiểm tra hoặc tên/ngày duyệt")
        for h in histories:
            if h["decision"] != "approve":
                continue
            if (h["review_status"] != "human_reviewed" or h.get("human_reviewed") is not True
                    or not h["reviewer"].strip() or not h["reviewed_at"].strip()
                    or not h["history_targets"] or not set(h["history_targets"]) <= {"3.10", "3.11"}):
                raise DataError("Phiếu lịch sử thiếu phạm vi hoặc tên/ngày duyệt")
    return {"questions": len(rows), "events": protocol["events"], "families": protocol["families"],
        "splits": protocol["splits"], "current_actions": protocol["current_actions"],
        "pending_questions": len(pending_questions), "pending_history": len(pending_history),
        "pending_required_history": len(pending_required),
        "history_promoted": 0, "protected_files_unchanged": len(protocol["unchanged_files"])}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "validate"))
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--require-review", action="store_true")
    args = parser.parse_args()
    if args.action == "prepare" and args.require_review:
        parser.error("--require-review dùng với validate")
    print(prepare(args.root, args.out) if args.action == "prepare" else
          validate(args.root, args.out, args.require_review), flush=True)


if __name__ == "__main__":
    main()
