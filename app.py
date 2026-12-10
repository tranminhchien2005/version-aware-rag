"""Vietnamese local UI. Run: python -m streamlit run app.py"""
import json
import uuid
from contextlib import nullcontext

import streamlit as st

from src.api_compare_ui import show_api_compare
from src.api_lifecycle import DOCUMENTATION_MODE, lifecycle_question
from src.cloud_corpus import cloud_corpus_enabled, provision_cloud_corpus
from src.common import ROOT, DataError, load_config, redact
from src.document_index import document_index_files, load_document_index
from src.file_cache import cached_file_hash
from src.compatibility_ui import show_scanner
from src.history_actions import claim_retry
from src.pipeline import can_retry_generation
from src.retrieve import lookup_sources
from src.runtime import index_files, make_pipeline, make_retriever
from src.source_ui import show_documentation_answer, show_passages, show_retrieved_sources

st.set_page_config(page_title="Hỏi đáp tài liệu Python", page_icon="📚", layout="wide")
uses_cloud_corpus = cloud_corpus_enabled(ROOT)
view = st.sidebar.radio("Chức năng", ["Hỏi đáp tài liệu", "Hỏi đáp Python 3.12", "Kiểm tra tương thích", "Tra cứu nguồn", "So sánh API", "Lịch sử hỏi đáp"], key="app_view")
if view == "Hỏi đáp Python 3.12":
    from src.qa312_ui import show_qa312
    show_qa312()
    st.stop()
if view == "Lịch sử hỏi đáp":
    if uses_cloud_corpus:
        st.info("Bản demo công khai giữ kết quả trong phiên hiện tại. Các lượt thực nghiệm đã lưu nằm ở trang Kết quả thực nghiệm.")
    else:
        from src.history_ui import show_history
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


@st.cache_resource
def cached_retriever(config_json, chunks_hash, vectors_hash, meta_hash, symbols_hash=None):
    # Every source of index identity is part of the cache key. Answers are not cached.
    return make_retriever(json.loads(config_json), get_document_index=lambda: get_document_index(ROOT))


@st.cache_resource
def cached_cloud_retriever(config_json, manifest_text):
    root = provision_cloud_corpus(ROOT)
    return make_retriever(json.loads(config_json), root=root, allow_model_download=True,
                          get_document_index=lambda: get_document_index(root))


def get_retriever():
    config_json = json.dumps(load_config(), sort_keys=True)
    if uses_cloud_corpus:
        return cached_cloud_retriever(config_json, (ROOT / "cloud_corpus.json").read_text(encoding="utf-8"))
    paths = index_files(ROOT)
    symbol_files = document_index_files(paths[0].parents[1])[2:]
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
    show_scanner(get_retriever)
    st.stop()
if view == "So sánh API":
    show_api_compare(get_source_index)
    st.stop()

st.title("Tra cứu nguồn" if sources_only else "Hỏi đáp tài liệu Python")
st.caption("Tìm đoạn tài liệu theo phiên bản." if sources_only
           else "Tra cứu Python 3.10 và 3.11 • Câu trả lời kèm bằng chứng gốc")
with st.form("question_form"):
    placeholder = ("Nhập tên API như random.sample hoặc câu hỏi về tài liệu" if sources_only
                   else "Ví dụ: tomllib trong Python 3.11 có ghi được file TOML không?")
    question = st.text_area("Câu hỏi", placeholder=placeholder, key="question_text")
    version_field, mode_field = (st, None) if sources_only else st.columns(2)
    selection = version_field.selectbox("Phiên bản", ["Chưa chọn", "3.10", "3.11", "So sánh 3.10 và 3.11"], key="requested_version")
    if not sources_only:
        mode_label = mode_field.selectbox("Cách trả lời", ["B — Lọc phiên bản", "C — Lọc và kiểm chứng", "A — Kho chung"], key="answer_mode")
        compare = st.checkbox("Chạy cả A, B, C để so sánh trên cùng câu hỏi", key="compare_modes")
    submitted = st.form_submit_button("Tra cứu", type="primary")

versions = [] if selection == "Chưa chọn" else (["3.10", "3.11"] if selection.startswith("So sánh") else [selection])
if sources_only:
    if submitted:
        try:
            st.session_state["source_lookup"] = lookup_sources(question, versions, "B", get_retriever,
                                                              get_document_index=get_source_index)
        except Exception as exc:
            st.session_state.pop("source_lookup", None)
            st.error(redact(str(exc)))
    result = st.session_state.get("source_lookup")
    if result:
        st.write(result["question"])
        show_passages(result)
    st.stop()

if submitted:
    mode = mode_label[0]
    pipeline = None
    try:
        pipeline = make_pipeline(retriever_factory=get_retriever, interaction_id=uuid.uuid4().hex,
                                 save_history=not uses_cloud_corpus)
        with st.spinner("Đang tìm bằng chứng và xử lý câu hỏi..."):
            if not compare and mode == "B" and (intent := lifecycle_question(question)):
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

labels = {"answer": "Có câu trả lời", "clarify": "Cần làm rõ", "insufficient_evidence": "Chưa đủ bằng chứng",
          "out_of_scope": "Ngoài phạm vi", "error": "Lỗi xử lý"}
for record in st.session_state.get("records", []):
    if record["mode"] == DOCUMENTATION_MODE:
        st.subheader("Đối chiếu trực tiếp tài liệu")
        st.caption(record["question"])
        show_documentation_answer(record)
        continue
    st.subheader("Cấu hình " + record["mode"])
    st.caption("Câu hỏi: " + record["question"] + " | Phiên bản: " + ", ".join(record["requested_versions"]))
    if record["status"] == "error":
        st.error(labels[record["status"]] + ": " + record["answer"])
        st.info(record["error"]["message"] if record.get("error") else "Kiểm tra cấu hình.")
    else:
        st.write("**" + labels[record["status"]] + "**")
        st.text(record["answer"])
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
                pipeline = make_pipeline(save_history=not uses_cloud_corpus)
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
                    pipeline = make_pipeline(save_history=not uses_cloud_corpus)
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
    for source in record["citations"]:
        with st.expander("{} · Python {} · {}".format(source["chunk_id"], source["source_version"], source["section"])):
            st.link_button("Mở tài liệu gốc", source["url"])
            st.text(source["text"])
            if source["evidence_role"] == "history_note":
                st.caption("Ghi chú lịch sử; chỉ dùng cho sự kiện đã được rà soát.")
    with st.expander("Chi tiết truy xuất và kiểm chứng"):
        st.write("Thời gian: {:.0f} ms".format(record["latency_ms"]))
        if record.get("question_coverage"):
            st.text("Đối chiếu với câu hỏi: " + record["question_coverage"]["reason"])
        st.json({"run_id": record["run_id"], "usage": record["usage"], "verification": record["verification"],
                 "retrieval": [{"id": item["chunk_id"], "score": item.get("score"), "version": item["source_version"],
                                "text": item["text"], "url": item["url"]} for item in record["evidence"]]})
