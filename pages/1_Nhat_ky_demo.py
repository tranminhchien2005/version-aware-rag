"""Offline playback of a saved provider response and the real dev retrieval."""
import streamlit as st

from src.core.common import ROOT, file_hash, read_json, read_jsonl


st.set_page_config(page_title="Nhật ký demo", layout="wide")
st.title("Nhật ký demo")
st.caption("Phát lại dữ liệu đã lưu trên máy. Màn hình này dùng được khi mất mạng.")
smoke = read_json(ROOT / "results/experiments/live_smoke.json")
st.subheader("Một lượt hỏi Gemini đã ghi lại")
st.write(smoke["records"][0]["question"])
mode = st.radio("Cấu hình đã chạy", [row["mode"] for row in smoke["records"]], horizontal=True)
record = next(row for row in smoke["records"] if row["mode"] == mode)
st.text(record["answer"])
st.caption(f"Trạng thái {record['status']} · run_id {record['run_id']}")
if record.get("paired_b_run_id"):
    st.write("Mã lượt B được C kiểm chứng", record["paired_b_run_id"])
    st.json(record["verification"], expanded=True)
for source in record["citations"]:
    with st.expander(source["chunk_id"] + " · " + source["section"]):
        st.text(source["text"])
        st.link_button("Mở nguồn trong trình duyệt", source["url"])

st.subheader("So sánh hai danh sách truy xuất")
trace = ROOT / "results/experiments/dev_retrieval_scope_fix_20261124.jsonl"
summary = read_json(ROOT / "results/experiments/dev_version_diagnostics_20261124.json")
if file_hash(trace) != summary["trace_sha256"]:
    st.error("Bảng đếm và nhật ký truy xuất thuộc hai lần chạy khác nhau.")
    st.stop()
rows = read_jsonl(trace)
st.table([{"Cấu hình": mode, "Câu đi tới truy xuất": counts["ready_questions"],
           "Đoạn đưa vào ngữ cảnh": counts["delivered_passages"],
           "Đoạn sai phiên bản": counts["ineligible_passages"],
           "Câu có ít nhất một đoạn sai phiên bản": counts["questions_with_ineligible_passages"]}
          for mode, counts in summary["modes"].items()])
st.caption("Một đoạn được tính là sai phiên bản khi không áp dụng được cho bất kỳ bản Python nào trong câu hỏi. Cùng một đoạn xuất hiện ở hai câu được đếm hai lượt.")
available = [row["question_id"] for row in rows if row["input_policy"]["status"] == "ready"]
selected = st.selectbox("Câu phát triển", available, index=available.index("dev02"))
question = next(row for row in rows if row["question_id"] == selected)
st.write(question["question"])
evidence = {item["chunk_id"]: item for item in question["evidence_candidates"]}
for column, mode in zip(st.columns(2), ("A", "B")):
    with column:
        st.write("**Cấu hình " + mode + "**")
        for rank, cid in enumerate(question["ranked_ids"][mode], 1):
            item = evidence[cid]
            with st.expander(f"{rank}. Python {item['source_version']} · {item['section']}"):
                st.caption(cid)
                st.text(item["text"])
st.caption("Đây là kết quả tìm nguồn trên dev. Độ đúng của câu trả lời cần được chấm riêng.")
