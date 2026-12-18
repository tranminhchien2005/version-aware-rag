"""Vietnamese local UI. Run: python -m streamlit run app.py"""
import json
import re
import subprocess
import uuid
from contextlib import nullcontext
from pathlib import Path

import streamlit as st

from src.ui.api_compare_ui import show_api_compare
from src.compatibility.api_lifecycle import DOCUMENTATION_MODE, lifecycle_question
from src.retrieval.cloud_corpus import cloud_corpus_enabled, provision_cloud_corpus
from src.core.common import (ROOT, PILOT_MODULES, PILOT_ROOT, PILOT_VERSIONS, STDLIB_ROOT,
                        DataError, corpus_root, load_config, read_json, redact)
from src.retrieval.document_index import document_index_files, load_document_index
from src.core.file_cache import cached_file_hash
from src.ui.compatibility_ui import show_scanner
from src.ui.history_actions import claim_retry
from src.ui.guide import (MODE_NAMES, MODES_HELP, offer_sources, show_examples, show_intro, show_navigation,
                          show_new_query)
from src.core.pipeline import can_retry_generation
from src.retrieval.retrieve import lookup_sources
from src.core.runtime import index_files, make_pipeline, make_retriever
from src.ui.search_mode import MODES, STANDARD, advanced_available, saved_mode, search_config
from src.ui.source_ui import (RESULT_LABELS, show_answer_citations, show_documentation_answer,
                           show_passages, show_result_download, show_retrieved_sources, show_version_note)

def cloud_revision():
    """Identify the checkout, or just the entry file on deployments without Git."""
    entry = Path(__file__).resolve()
    if (entry.parent / ".git").exists():
        try:
            sha = subprocess.check_output(
                ["git", "rev-parse", "--verify", "HEAD"], cwd=entry.parent, stderr=subprocess.DEVNULL,
                timeout=2, text=True,
            ).strip()
            if re.fullmatch(r"[0-9a-f]{40}", sha):
                return f"Git · {sha[:12]}"
        except (OSError, subprocess.SubprocessError):
            pass
    return f"app.py · SHA-256 · {cached_file_hash(entry)[:12]}"


st.set_page_config(page_title="Hỏi đáp tài liệu Python", page_icon="📚", layout="wide")
uses_cloud_corpus = cloud_corpus_enabled(ROOT)
view = show_navigation(uses_cloud_corpus)
if uses_cloud_corpus:
    st.sidebar.caption(cloud_revision())
if view == "Hỏi đáp Python 3.12":
    from src.ui.qa312_ui import show_qa312
    show_qa312()
    st.stop()
if view == "Lịch sử hỏi đáp":
    if uses_cloud_corpus:
        show_intro("Lịch sử hỏi đáp", "Bản công khai chỉ giữ kết quả trong phiên hiện tại.",
                   steps=("Trở lại **Hỏi đáp tài liệu** để xem lượt vừa hỏi.",
                          "Dùng nút tải bên dưới kết quả để giữ một bản trên máy.",
                          "Mở **Nhật ký demo** nếu bạn muốn xem một ví dụ có sẵn."),
                   tip="Khi chạy ứng dụng trên máy riêng, bạn có thể tìm và mở lại các lượt đã lưu.")
        st.info("Bạn nên tải câu trả lời cần giữ trước khi đóng trang hoặc gửi câu hỏi mới.")
    else:
        from src.ui.history_ui import show_history
        show_history()
    st.stop()
sources_only = view == "Tra cứu nguồn"


def file_revisions(paths):
    return tuple(cached_file_hash(path) if path.is_file() else None for path in paths)


@st.cache_resource(max_entries=1)
def cached_document_index(root, revision):
    index = load_document_index(root)
    if file_revisions(document_index_files(root)) != revision:
        raise DataError("Chỉ mục văn bản vừa thay đổi trong khi nạp. Vui lòng thử lại.")
    return index


def get_document_index(root):
    return cached_document_index(str(root), file_revisions(document_index_files(root)))


def get_source_index():
    root = provision_cloud_corpus(ROOT) if uses_cloud_corpus else ROOT
    return get_document_index(root)


@st.cache_resource(max_entries=3)
def cached_retriever(config_json, chunks_hash, vectors_hash, meta_hash, symbols_hash=None):
    # Every source of index identity is part of the cache key. Answers are not cached.
    config = json.loads(config_json)
    root = corpus_root(config)
    return make_retriever(config, root=root, get_document_index=lambda: get_document_index(root))


@st.cache_resource
def cached_cloud_retriever(config_json, manifest_text):
    root = provision_cloud_corpus(ROOT)
    return make_retriever(json.loads(config_json), root=root, allow_model_download=True,
                          get_document_index=lambda: get_document_index(root))


def get_retriever(config=None):
    config = load_config() if config is None else config
    config_json = json.dumps(config, sort_keys=True)
    if uses_cloud_corpus:
        return cached_cloud_retriever(config_json, (ROOT / "cloud_corpus.json").read_text(encoding="utf-8"))
    paths = index_files(corpus_root(config))
    symbol_files = document_index_files(paths[0].parents[2])[2:]
    hashes = file_revisions(paths)
    return cached_retriever(config_json, *hashes,
                            symbols_hash=file_revisions(symbol_files))


def retry_generation(pipeline, previous):
    retried = pipeline.retry_generation(previous)
    records = st.session_state["records"]
    paired = [r for r in records if r.get("paired_b_run_id") == previous["run_id"]]
    verified = pipeline.verify_b(retried) if paired else None
    replacements = {previous["run_id"]: retried}
    replacements.update({r["run_id"]: verified for r in paired})
    st.session_state["records"] = [replacements.get(r["run_id"], r) for r in records]
    if previous["mode"] == "B":
        drafts = dict(st.session_state.get("b_drafts", {}))
        drafts.pop(previous["run_id"], None)
        drafts[retried["run_id"]] = retried
        st.session_state["b_drafts"] = drafts


if view == "Kiểm tra tương thích":
    with st.sidebar.expander("Thử math.sumprod"):
        st.write("Dán đoạn này vào ô Mã Python. Chọn 3.11 rồi đổi sang 3.12 để xem cảnh báo thay đổi.")
        st.code("import math\nprint(math.sumprod([1, 2], [3, 4]))", language="python")
    show_scanner(get_retriever)
    st.stop()
if view == "So sánh API":
    show_api_compare(get_source_index)
    st.stop()

def switch_corpus():
    for key in ("records", "b_drafts", "source_lookup", "requested_version"):
        st.session_state.pop(key, None)


def pilot_ready(root):
    try:
        checks = read_json(root / "checks.json")
        snapshot = read_json(root / "snapshot.json")
        expected = 36 if root == STDLIB_ROOT else 24
        return (len(checks["rows"]) == expected and all(row["passed"] for row in checks["rows"])
                and checks["corpus"] == snapshot["corpus_version"]
                and snapshot.get("index_version", checks["corpus"]) == read_json(root / "data/corpus/index/meta.json")["corpus_version"]
                and all(p.is_file() for p in index_files(root))
                and (root != STDLIB_ROOT or (root / "data/corpus/index/api_symbols.json").is_file()))
    except (OSError, ValueError, KeyError, TypeError, DataError):
        return False


if sources_only:
    show_intro("Tra cứu nguồn", "Tìm đoạn tài liệu Python theo tên hàm hoặc mô tả. **Không cần Gemini.**",
               steps=("Nhập `tomllib.loads` hoặc mô tả việc bạn muốn làm bằng tiếng Việt.",
                      "Chọn **3.11** rồi nhấn **Tra cứu**. Chọn một cặp phiên bản để tìm ở cả hai.",
                      "Mở đoạn có tiêu đề phù hợp rồi chọn **Mở tài liệu gốc** để đọc đầy đủ."),
               tip="Thiếu nguồn cho một phiên bản chưa đủ để kết luận hàm không tồn tại. "
                   "Dùng **So sánh API** để tìm ghi chú thêm hoặc gỡ hàm.")
else:
    show_intro("Hỏi đáp tài liệu Python", "Đặt câu hỏi bằng tiếng Việt và xem nguồn theo phiên bản. "
               "Mới bắt đầu? Chọn **B — Lọc phiên bản**.",
               steps=("Thử hỏi “`tomllib.loads` trả về kiểu dữ liệu gì?” hoặc chọn mẫu **Python 3.11** khi biểu mẫu trống.",
                      "Chọn phiên bản khớp với câu hỏi. Giữ **B — Lọc phiên bản** rồi nhấn **Tra cứu**.",
                      "Ở phần **Đối chiếu từng ý**, mở một ý để đọc nguồn. Muốn kiểm tra từng ý bằng Gemini, chọn **C**."),
               tip="**Chưa có Gemini?** Chọn **Tra cứu nguồn** để tự đọc tài liệu. "
                   "Mở **Nhật ký demo** để xem một câu trả lời đã lưu.")
full_ready = not uses_cloud_corpus and pilot_ready(STDLIB_ROOT)
small_ready = not uses_cloud_corpus and pilot_ready(PILOT_ROOT)
pilot = (full_ready or small_ready) and st.toggle(
    "Thử kho Python 3.10 – 3.12", key="pilot_312", on_change=switch_corpus,
    help="Tắt để quay lại kho đầy đủ Python 3.10 và 3.11. Đổi kho sẽ xóa kết quả đang hiển thị.")
options = ["Chưa chọn", "3.10", "3.11", "So sánh 3.10 và 3.11"]
active_root = ROOT
if pilot:
    small = small_ready and (not full_ready or st.toggle(
        "Dùng kho rút gọn 6 mô đun", key="small_312", on_change=switch_corpus))
    active_root = PILOT_ROOT if small else STDLIB_ROOT
    options.insert(3, PILOT_VERSIONS[-1])
    options.extend(["So sánh 3.10 và 3.12", "So sánh 3.11 và 3.12"])
    if small:
        st.caption("Kho rút gọn · " + ", ".join(PILOT_MODULES)
                   + ". Chưa có trang tomllib cho 3.10. Chọn một bản hoặc một cặp.")
    else:
        st.caption("Thư viện chuẩn Python · 320 trang của 3.12. Chọn một phiên bản hoặc một cặp để đối chiếu.")
else:
    if st.session_state.get("requested_version") not in (None, *options):
        st.session_state.pop("requested_version", None)
available = advanced_available()
if not available and st.session_state.get("search_mode") not in (None, STANDARD):
    st.session_state["search_mode"] = STANDARD
with st.form("question_form"):
    placeholder = ("Ví dụ · random.sample" if sources_only
                   else "Ví dụ · tomllib trong Python 3.11 có ghi được tệp TOML không?")
    question = st.text_area("Tên hàm hoặc mô tả" if sources_only else "Câu hỏi của bạn",
                            placeholder=placeholder, key="question_text", height=96)
    field_count = 1 if sources_only else 2
    fields = st.columns(field_count + 1 if available else field_count)
    version_field = fields[0]
    selection = version_field.selectbox("Phiên bản Python", options, key="requested_version",
                                        help="Chọn một bản hoặc một cặp để so sánh. Bạn có thể để Chưa chọn "
                                             "nếu đã ghi rõ phiên bản trong câu hỏi.")
    if not sources_only:
        mode_label = fields[1].selectbox("Cách trả lời", [f"{m} — {MODE_NAMES[m]}" for m in "BCA"],
                                         key="answer_mode", help=MODES_HELP)
    search_mode = STANDARD
    if available:
        search_mode = fields[-1].selectbox(
            "Tìm kiếm", MODES, key="search_mode",
            help="Giữ Tiêu chuẩn cho tên hàm cụ thể. Thử Nâng cao khi chỉ biết mô tả bằng tiếng Việt.")
    if not sources_only:
        compare = st.checkbox("So sánh cả A, B và C · Có thể tốn thêm lượt gọi Gemini", key="compare_modes",
                              help="Khi bật, ứng dụng chạy cả ba cách thay cho lựa chọn ở trên.")
    submitted = st.form_submit_button("Tra cứu", type="primary", use_container_width=True)

if not submitted and not st.session_state.get("source_lookup" if sources_only else "records"):
    show_examples(sources_only)
with st.popover("Cách tìm kiếm" if sources_only else "Khi nào nên dùng A, B hoặc C?", icon=":material/info:"):
    if not sources_only:
        st.markdown(MODES_HELP)
        st.markdown("C dùng lại các đoạn nguồn B tìm được. Nếu thiếu nguồn, hãy thử thêm tên hàm "
                    "và phiên bản vào câu hỏi. Mở **Kết quả thực nghiệm → P1.4** ở thanh bên "
                    "để xem kết quả lượt 17/12 do Trần Minh Chiến chấm và lý do từng câu mất điểm.")
    if available:
        st.caption("Nâng cao hỗ trợ câu mô tả tiếng Việt không dấu. Chế độ này có thể chậm hơn và bỏ sót nguồn.")
    else:
        st.selectbox("Tìm kiếm", MODES, key="search_mode", disabled=True)
        if uses_cloud_corpus:
            st.caption("Bản công khai chỉ hỗ trợ tìm kiếm Tiêu chuẩn.")
        else:
            st.caption("Để bật tìm kiếm Nâng cao, tải ViT5 bằng `python -m src.retrieval.vi_accents` rồi tải lại trang.")

versions = [] if selection == "Chưa chọn" else selection.removeprefix("So sánh ").split(" và ")


def active_config():
    return load_config(active_root) if pilot else load_config()


if sources_only:
    if submitted:
        try:
            config = search_config(active_config(), search_mode)
            with st.spinner("Đang tìm tài liệu…"):
                result = lookup_sources(question, versions, "B", lambda: get_retriever(config),
                                        get_document_index=(lambda: get_document_index(active_root)) if pilot else get_source_index,
                                        pilot=pilot)
            st.session_state["source_lookup"] = dict(result, search_mode=search_mode)
        except Exception as exc:
            st.session_state.pop("source_lookup", None)
            st.error(redact(str(exc)))
    result = st.session_state.get("source_lookup")
    if result:
        st.subheader("Kết quả tra cứu")
        st.text(result["question"])
        if result.get("symbol"):
            st.caption("Tra cứu trực tiếp theo tên API")
        elif result["status"] == "ready":
            st.caption("Tìm kiếm · " + result.get("search_mode", STANDARD))
        show_passages(result)
        show_new_query(sources_only=True)
    st.stop()

if submitted:
    mode = mode_label[0]
    pipeline = None
    try:
        config = search_config(active_config(), search_mode)
        pipeline = make_pipeline(retriever_factory=lambda: get_retriever(config), config=config,
                                 interaction_id=uuid.uuid4().hex, save_history=not uses_cloud_corpus)
        with st.spinner("Đang tìm bằng chứng và xử lý câu hỏi..."):
            if not pilot and not compare and mode == "B" and (intent := lifecycle_question(question)):
                records = [pipeline.run_documentation(question, versions, intent, get_source_index)]
                st.session_state["b_drafts"] = {}
            elif not compare and mode == "C":
                b_record, c_record = pipeline.run_verified(question, versions)
                records = [c_record]
                st.session_state["b_drafts"] = {b_record["run_id"]: b_record}
            else:
                records = pipeline.run_paired(question, versions) if compare else [pipeline.run(question, versions, mode)]
                st.session_state["b_drafts"] = {r["run_id"]: r for r in records if r["mode"] == "B"}
            st.session_state["records"] = records
    except Exception as exc:
        st.session_state["records"] = []
        st.error("Không khởi tạo được ứng dụng: " + redact(str(exc)))
    finally:
        if pipeline is not None:
            pipeline.close()

current_records = st.session_state.get("records", [])
if current_records and current_records[0]["mode"] != DOCUMENTATION_MODE:
    corpus_label = " · Kho thử nghiệm 3.10 – 3.12" if current_records[0].get("config", {}).get("pilot_312") else ""
    st.caption("Tìm kiếm · " + saved_mode(current_records[0]) + corpus_label)
for record in current_records:
    if record["mode"] == DOCUMENTATION_MODE:
        st.subheader("Đối chiếu trực tiếp tài liệu")
        st.caption(record["question"])
        show_documentation_answer(record)
        continue
    st.subheader(f"{record['mode']} · {MODE_NAMES[record['mode']]}")
    st.caption(record["question"] + " · Python " + (", ".join(record["requested_versions"]) or "chưa chọn phiên bản"))
    if record["status"] == "error":
        st.error(RESULT_LABELS[record["status"]] + ": " + record["answer"])
        st.info(record["error"]["message"] if record.get("error") else "Kiểm tra cấu hình.")
    else:
        with st.container(key="response_" + record["mode"]):
            st.write("**" + RESULT_LABELS[record["status"]] + "**")
            st.text(record["answer"])
            if record["status"] == "answer":
                st.caption("Mở từng ý bên dưới để xem đoạn trích và đối chiếu với tài liệu gốc.")
            elif record["status"] == "insufficient_evidence":
                st.caption("Thử thêm tên hàm, kiểm tra phiên bản hoặc chọn Tra cứu nguồn để tự đọc tài liệu.")
            elif record["status"] == "out_of_scope" and not pilot:
                st.caption("Với Python 3.12, mở **Hỏi đáp Python 3.12** ở thanh bên để xem các thư viện được hỗ trợ.")
            elif record["status"] == "clarify":
                st.caption("Kiểm tra câu hỏi và chọn phiên bản tương ứng trong biểu mẫu phía trên rồi nhấn **Tra cứu**.")
    if len(current_records) == 1:
        show_version_note(record, get_source_index)
    show_retrieved_sources(record)
    if record["status"] == "error":
        b_record = st.session_state.get("b_drafts", {}).get(record.get("paired_b_run_id"))
        failed_generation = record if can_retry_generation(record) else None
        # In C-only mode the failed B is hidden; offer its generation retry here.
        if (record["mode"] == "C" and b_record and can_retry_generation(b_record)
                and not any(r["run_id"] == b_record["run_id"] for r in st.session_state["records"])):
            failed_generation = b_record
        if failed_generation and st.button("Thử lại tạo câu trả lời", key="generate_retry_" + record["run_id"]):
            pipeline = None
            try:
                pipeline = make_pipeline(config=active_config(), save_history=not uses_cloud_corpus)
                guard = nullcontext() if uses_cloud_corpus else claim_retry(pipeline.log_path, failed_generation["run_id"])
                with guard, st.spinner("Đang thử lại với các đoạn nguồn đã lấy..."):
                    retry_generation(pipeline, failed_generation)
                st.rerun()
            except Exception as exc:
                st.error(redact(str(exc)))
            finally:
                if pipeline is not None:
                    pipeline.close()
        if (record["mode"] == "C" and b_record and b_record["status"] == "answer"
                and (record.get("error") or {}).get("retryable")):
            if st.button("Thử lại kiểm chứng", key="retry_" + record["run_id"]):
                pipeline = None
                try:
                    pipeline = make_pipeline(config=active_config(), save_history=not uses_cloud_corpus)
                    guard = nullcontext() if uses_cloud_corpus else claim_retry(pipeline.log_path, record["run_id"])
                    with guard, st.spinner("Đang kiểm chứng lại câu trả lời đã lưu..."):
                        retried = pipeline.verify_b(b_record, previous_c=record)
                    st.session_state["records"] = [
                        retried if r["run_id"] == record["run_id"] else r for r in st.session_state["records"]]
                    st.rerun()
                except Exception as exc:
                    st.error(redact(str(exc)))
                finally:
                    if pipeline is not None:
                        pipeline.close()
    if record.get("generation_attempt", 1) > 1:
        st.caption(f"Đã thử lại bước tạo câu trả lời {record['generation_attempt'] - 1} lần.")
    if record["mode"] == "C" and record["status"] == "answer":
        st.caption("Bộ kiểm chứng đánh giá các nhận định là có căn cứ. Hãy đối chiếu tài liệu gốc khi sử dụng.")
    show_answer_citations(record)
    with st.expander("Chi tiết truy xuất và kiểm chứng"):
        st.write("Thời gian: {:.0f} ms".format(record["latency_ms"]))
        if record.get("question_coverage"):
            st.text("Đối chiếu với câu hỏi: " + record["question_coverage"]["reason"])
        st.json({"run_id": record["run_id"], "usage": record["usage"], "verification": record["verification"],
                 "retrieval": [{"id": item["chunk_id"], "score": item.get("score"), "version": item["source_version"],
                                "text": item["text"], "url": item["url"]} for item in record["evidence"]]})

if current_records and all(r["status"] in ("error", "insufficient_evidence") for r in current_records):
    requested = current_records[0]["requested_versions"]
    target = "So sánh " + " và ".join(requested) if len(requested) == 2 else next(iter(requested), "Chưa chọn")
    offer_sources(current_records[0]["question"], target if target in options else "Chưa chọn")
show_result_download(current_records)
if current_records:
    show_new_query(sources_only=False)
