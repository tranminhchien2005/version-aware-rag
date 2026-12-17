"""Offline playback of a saved provider response and the real dev retrieval."""
import streamlit as st

from src.core.common import ROOT, file_hash, read_json, read_jsonl
from src.ui.guide import MODE_NAMES, MODES_HELP, apply_theme, show_intro
from src.ui.source_ui import RESULT_LABELS, show_claim_review


st.set_page_config(page_title="Nhật ký demo", layout="wide")
apply_theme()
show_intro("Nhật ký demo", "Xem lại một câu hỏi đã có câu trả lời và nguồn trích dẫn. "
           "Bạn có thể thử cả ba cách mà không cần gọi Gemini.",
           steps=("Đọc câu hỏi về `tomllib` rồi chọn **B** để xem câu trả lời theo phiên bản.",
                  "Chọn **C** và mở **Ý 1** để xem vì sao nguồn ủng hộ câu trả lời.",
                  "Ở phần tiếp theo, so sánh phiên bản của các đoạn A và B tìm được cho một câu hỏi khác."),
           tip="Đây là ví dụ đã ghi sẵn. Muốn xem điểm trên cả bộ câu hỏi, mở **Kết quả thực nghiệm**.")
smoke = read_json(ROOT / "results/experiments/live_smoke.json")
st.subheader(smoke["records"][0]["question"])
mode = st.radio("Cách trả lời", [row["mode"] for row in smoke["records"]], horizontal=True,
                format_func=lambda m: f"{m} · {MODE_NAMES[m]}", help=MODES_HELP)
record = next(row for row in smoke["records"] if row["mode"] == mode)
with st.container(key="response_" + mode):
    st.markdown("**" + RESULT_LABELS[record["status"]] + "**")
    st.text("\n".join(c["text"] for c in record["claims"]) or record["answer"])
    st.caption({"A": "A tìm trong cả kho, nên bạn cần kiểm tra phiên bản của nguồn.",
                "B": "B chỉ tìm nguồn phù hợp với phiên bản đã hỏi.",
                "C": "C đối chiếu từng ý của B với nguồn. Mở từng ý để đọc lý do."}[mode])
show_claim_review(record)
for source in record["citations"]:
    with st.expander("Nguồn · Python " + source["source_version"] + " · " + source["section"]):
        st.text(source["text"])
        st.caption(source["chunk_id"])
        st.link_button("Mở nguồn trong trình duyệt", source["url"])
with st.expander("Mã lượt và dữ liệu gốc"):
    st.caption("Mã lượt · " + record["run_id"])
    st.text(record["answer"])
    if record.get("paired_b_run_id"):
        st.caption("Mã lượt B được C kiểm chứng · " + record["paired_b_run_id"])
        st.json(record["verification"], expanded=True)

st.divider()
st.subheader("Lọc phiên bản có tác dụng gì?")
st.write("Bảng dưới dùng một bộ câu hỏi khác để kiểm tra các đoạn tài liệu A và B tìm được. "
         "Cột cuối đếm số câu có ít nhất một đoạn sai phiên bản.")
trace = ROOT / "results/experiments/dev_retrieval_scope_fix_20261124.jsonl"
summary = read_json(ROOT / "results/experiments/dev_version_diagnostics_20261124.json")
if file_hash(trace) != summary["trace_sha256"]:
    st.error("Bảng đếm và nhật ký truy xuất thuộc hai lần chạy khác nhau.")
    st.stop()
rows = read_jsonl(trace)
st.table([{"Cách tìm": mode, "Số câu đã tìm nguồn": counts["ready_questions"],
           "Tổng số đoạn": counts["delivered_passages"],
           "Đoạn sai phiên bản": counts["ineligible_passages"],
           "Câu bị ảnh hưởng": counts["questions_with_ineligible_passages"]}
          for mode, counts in summary["modes"].items()])
st.caption("Một đoạn được tính là sai phiên bản khi không áp dụng được cho bất kỳ bản Python nào trong câu hỏi. Cùng một đoạn xuất hiện ở hai câu được đếm hai lượt.")
available = [row["question_id"] for row in rows if row["input_policy"]["status"] == "ready"]
selected = st.selectbox("Chọn một câu để xem nguồn của A và B", available, index=available.index("dev02"))
question = next(row for row in rows if row["question_id"] == selected)
st.write(question["question"])
evidence = {item["chunk_id"]: item for item in question["evidence_candidates"]}
for column, mode in zip(st.columns(2), ("A", "B")):
    with column:
        st.markdown(f"**{mode} · {MODE_NAMES[mode]}**")
        for rank, cid in enumerate(question["ranked_ids"][mode], 1):
            item = evidence[cid]
            with st.expander(f"{rank}. Python {item['source_version']} · {item['section']}"):
                st.caption(cid)
                st.text(item["text"])
st.caption("Tìm được nguồn đúng phiên bản là một bước. Độ đúng của câu trả lời cần được chấm riêng.")
