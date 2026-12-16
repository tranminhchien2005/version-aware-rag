"""Replay the approved test run directly from its portable archive."""
import json
from io import BytesIO
from zipfile import ZipFile

import streamlit as st

from src.core.common import ROOT, digest

ARCHIVE = ROOT / "results/experiments/test24_gemini_scored_20261124.zip"
ARCHIVE_SHA256 = "f2bdf745c35b9704b75a8bf4cc5849b6311046e10ee75af2ca540011f2e90cda"
LABELS = {
    "answer": "Trả lời", "clarify": "Hỏi lại phiên bản",
    "insufficient_evidence": "Thiếu bằng chứng", "out_of_scope": "Ngoài phạm vi",
    "error": "Lỗi xử lý hoặc dịch vụ",
}


@st.cache_data(show_spinner=False)
def read_experiment(content):
    if digest(content) != ARCHIVE_SHA256:
        raise ValueError("Gói kết quả khác bản đã duyệt ngày 24/11/2026.")
    with ZipFile(BytesIO(content)) as archive:
        def rows(name):
            return [json.loads(line) for line in archive.read(name).splitlines() if line.strip()]

        questions = {q["question_id"]: q for q in rows("questions.jsonl")}
        runs = {(r["question_id"], r["mode"]): r for r in rows("runs.jsonl")}
        reviews = {r["run_id"]: r for r in rows("review_final.jsonl")}
        metrics = json.loads(archive.read("metrics_final.json"))["all"]
    return questions, runs, reviews, metrics


st.set_page_config(page_title="Kết quả thực nghiệm", layout="wide")
st.title("Kết quả thực nghiệm")
st.caption("24 câu hỏi · 3 cấu hình · 1 lần chạy Gemini ngày 24/11/2026. Trang phát lại kết quả và điểm đã duyệt từ máy.")
try:
    questions, runs, reviews, metrics = read_experiment(ARCHIVE.read_bytes())
except (OSError, ValueError) as exc:
    st.error(f"Không đọc được kết quả. Kiểm tra tệp {ARCHIVE.name} trong thư mục results.")
    st.caption(str(exc))
    st.stop()

table = []
for key, label in [
    ("retrieval_sufficient", "Tìm đủ nguồn chuẩn trên các câu có đáp án"),
    ("accuracy_gold_answerable", "Đúng và đủ trên các câu có đáp án"),
    ("accuracy_when_answered", "Đúng và đủ trong số câu đã trả lời"),
    ("coverage_all", "Trả lời trên toàn bộ tập"),
    ("error_rate", "Lỗi trên toàn bộ tập"),
]:
    row = {"Phép đo": label}
    for mode in "ABC":
        value = metrics[mode][key]
        row[mode] = f"{value['numerator']}/{value['denominator']}"
    table.append(row)
st.table(table)

ids = list(questions)
qid = st.selectbox("Câu test", ids, index=ids.index("test05"))
question = questions[qid]
st.subheader(question["question"])
st.caption("Hành động mong đợi · " + LABELS[question["expected_action"]])
if question["gold_claims"]:
    with st.expander("Đáp án đã duyệt"):
        for claim in question["gold_claims"]:
            st.write(claim)

for column, mode, title in zip(st.columns(3), "ABC", ["Kho chung", "Lọc phiên bản", "Kiểm chứng B"]):
    record = runs[qid, mode]
    review = reviews[record["run_id"]]
    with column:
        st.markdown(f"**{mode} · {title}**")
        st.caption(LABELS[record["status"]])
        st.text(record["answer"])
        if record["status"] == "answer":
            if review["answer_correct"]:
                st.success("Đã chấm · Đúng và đủ")
            else:
                st.warning("Đã chấm · Sai hoặc thiếu ý")
            st.write(review["notes"])
        if record.get("missing_versions"):
            st.warning("Bản nháp thiếu Python " + ", ".join(record["missing_versions"]))
        if record.get("error"):
            st.info(record["error"]["message"])
        with st.expander("Mã lượt và bằng chứng"):
            st.caption("Mã lượt · " + record["run_id"])
            if record.get("paired_b_run_id"):
                st.caption("Bản B đã dùng · " + record["paired_b_run_id"])
            for verdict in record["verification"]:
                st.write(f"{verdict['claim_id']} · {verdict['label']}")
                st.text(verdict["reason"])
            cited = {source["chunk_id"] for source in record["citations"]}
            for source in record["evidence"]:
                tag = " · Đã trích dẫn" if source["chunk_id"] in cited else ""
                st.caption(f"Python {source['source_version']} · {source['chunk_id']}{tag}")
                st.text(source["text"])
                st.markdown(f"[{source['section']}]({source['url']})")
