"""Compare dated measurements, show review status and replay the November study."""
from collections import Counter
import json
from io import BytesIO
from zipfile import ZipFile

import streamlit as st

from src.core.common import ROOT, digest
from src.ui.guide import apply_theme, show_intro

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


def score_cards(values, rates):
    for column, mode, label, rate in zip(st.columns(3), "ABC", ("Kho chung", "Lọc phiên bản", "Kiểm chứng B"), rates):
        with column.container(border=True):
            st.metric(f"{mode} · {label}", values[mode])
            st.progress(float(rate), text=f"{rate:.2%} đúng và đủ".replace(".", ","))


def show_december_rerun():
    st.subheader("P1.4 · Kết quả ngày 17/12/2026")
    st.caption("AI chấm sơ bộ trên 48 câu đã duyệt. Điểm lượt này chưa được người duyệt xác nhận. "
               "Kể cả khi từ chối hoặc gặp lỗi, câu hỏi vẫn được tính vào tổng số 48.")
    path = ROOT / "results/experiments/p14_20261217/metrics.json"
    outcomes = {
        "correct": "Đúng và đủ", "wrong": "Sai hoặc thiếu ý",
        "insufficient_evidence": "Thiếu nguồn", "blocked": "C chặn nháp sai",
        "503": "Lỗi Gemini 503", "invalid_evidence_ids": "Mã trích dẫn không hợp lệ",
    }
    try:
        data = json.loads(path.read_bytes())
        rows = data["questions"]
        counts = {m: Counter(row[m] for row in rows) for m in "ABC"}
        if (len(rows) != 48 or len({row["id"] for row in rows}) != 48
                or any(set(c) - outcomes.keys() for c in counts.values())):
            raise ValueError
    except (OSError, ValueError, TypeError, KeyError):
        st.error("Không đọc được đủ 48 kết quả ngày 17/12. Hãy kiểm tra tệp metrics.json của lượt này.")
        return
    score_cards({m: f"{counts[m]['correct']}/48" for m in "ABC"},
                [counts[m]["correct"] / 48 for m in "ABC"])
    st.markdown("**B và C cùng đúng 37 câu.** C giữ cả 37 câu đúng và chặn 2 trong 3 câu sai của B. "
                "Trong các câu đã trả lời, B đúng **37/40** (92,50%) và C đúng **37/38** (97,37%).")
    st.table([{"Kết quả": label, **{m: counts[m][key] for m in "ABC"}} for key, label in outcomes.items()])
    st.subheader("Vì sao C mất điểm ở 11 câu?")
    st.markdown(
        "- **7 câu thiếu nguồn.** Cả 7 đều mô tả tác vụ mà không nêu tên hàm. Có 4 câu tìm sai mô đun "
        "và 3 câu tìm đúng mô đun nhưng thiếu đoạn về hàm cần hỏi. Ví dụ, với câu hỏi về `marshal`, "
        "cả 5 đoạn tìm được đều nói về `bytes`, thiếu `marshal.loads`.\n"
        "- **2 câu bị chặn.** B nhầm `ISEOF` với `ISTERMINAL` và thiếu mục đích lấy từng gợi ý của "
        "`state`. C từ chối cả hai nên người hỏi vẫn chưa nhận được đáp án.\n"
        "- **1 câu lỗi 503.** Gemini quá tải khi B tạo câu trả lời về `venv.EnvBuilder`. C dùng lại B "
        "nên cùng ghi nhận lỗi ở câu này.\n"
        "- **1 câu trả lời sai.** C bỏ lọt nhầm lẫn giữa đường dẫn cố định của OpenSSL và đường dẫn "
        "đã kiểm tra sự tồn tại trong `ssl.get_default_verify_paths()`."
    )
    st.caption("Ngày 15/12, A đúng 30 câu, B đúng 33 câu, C đúng 31 câu. Lượt mới có ít lỗi dịch vụ hơn. "
               "Hai câu bị chặn đã được dùng để sửa C, nên cần đề mới để đánh giá khả năng áp dụng rộng hơn.")
    with st.expander("Đối chiếu từng câu · 17/12"):
        st.dataframe([{"Mã": row["id"], "API": row["api"],
                       **{m: outcomes[row[m]] for m in "ABC"}} for row in rows], hide_index=True)


def show_scores(folder, title, explanation):
    st.subheader(title)
    st.caption(explanation)
    path = ROOT / "results/experiments" / folder / "metrics.json"
    try:
        metrics = json.loads(path.read_bytes())["all"]
        measures = [
            ("accuracy_gold_answerable", "Đúng và đủ trên số câu cần trả lời"),
            ("accuracy_when_answered", "Đúng và đủ trong số câu đã trả lời"),
            ("retrieval_sufficient", "Tìm đủ nguồn để trả lời"),
            ("coverage_all", "Đã trả lời trên toàn bộ đề"),
            ("citation_precision", "Liên kết trích dẫn đúng"),
            ("citation_completeness", "Nhận định đủ căn cứ"),
            ("version_error_rate", "Gán sai phiên bản khi trả lời"),
            ("error_rate", "Lỗi trên toàn bộ đề"),
        ]
        table = []
        for key, label in measures:
            row = {"Chỉ số": label}
            for mode in "ABC":
                score = metrics[mode][key]
                row[mode] = f"{score['numerator']}/{score['denominator']}"
            table.append(row)
        rates = [metrics[m]["accuracy_gold_answerable"]["value"] for m in "ABC"]
        if not all(isinstance(v, (int, float)) and 0 <= v <= 1 for v in rates):
            raise ValueError
    except (OSError, ValueError, TypeError, KeyError):
        st.error(f"Không đọc được bảng điểm {folder}. Kiểm tra tệp metrics.json của bộ này.")
        return
    score_cards(table[0], rates)
    st.markdown(f"**Cách đọc điểm B** · B trả lời đúng và đủ **{table[0]['B']}** câu cần trả lời. "
                f"Nếu chỉ xét các câu B đã trả lời, tỷ lệ là **{table[1]['B']}**.")
    st.table(table)
    st.caption("Mỗi ô ghi số trường hợp trên tổng số được xét. Hai dòng cuối càng thấp càng tốt. "
               "Điểm được duyệt theo lô từ đề xuất của AI. Trang này chỉ đọc dữ liệu đã lưu.")


st.set_page_config(page_title="Kết quả thực nghiệm", layout="wide")
apply_theme()
show_intro("Kết quả thực nghiệm", "So sánh ba cách trả lời trên cùng bộ câu hỏi. "
           "**A** tìm trong kho chung, **B** lọc theo phiên bản, **C** kiểm chứng câu trả lời của B.",
           steps=("Chọn **P1.4** để xem 48 câu hoặc **P0** để xem bộ 24 câu trước đó.",
                  "Đọc số câu đúng và đủ ở ba ô đầu. Xem thêm số câu đã trả lời và số lỗi trong bảng.",
                  "Muốn xem cách chấm? Chọn **Phát lại từng câu · 24/11**, mở **Đáp án đã duyệt** của test05 rồi đối chiếu A, B, C."),
           tip="Bản phát lại là lần chạy riêng ngày 24/11. Dù cùng có 24 câu, điểm của lần này không phải điểm P0.")
latest, baseline, replay = st.tabs(["P1.4 · 48 câu", "P0 · 24 câu", "Phát lại từng câu · 24/11"])
with latest:
    study = st.radio("Lượt chạy P1.4", ["17/12 · AI chấm sơ bộ", "15/12 · Đã duyệt"], horizontal=True)
    if study.startswith("17/12"):
        show_december_rerun()
    else:
        show_scores("p14_20261215", "P1.4 · Kết quả ngày 15/12/2026",
                    "Cả 48 câu đều cần câu trả lời. Khi tính điểm trên toàn bộ đề, lượt lỗi hoặc từ chối vẫn nằm trong mẫu số.")
with baseline:
    show_scores("p0_20261213", "P0 · Kết quả ngày 13/12/2026",
                "Trong 24 câu, 20 câu cần trả lời và 4 câu kiểm tra cách xử lý yêu cầu. "
                "Điểm đúng và đủ chỉ tính trên 20 câu cần trả lời. Hãy so sánh A, B, C trong cùng một bộ vì P0 và P1.4 dùng đề khác nhau.")
with replay:
    st.caption("Chọn một trong 24 câu hỏi để xem lại câu trả lời của A, B và C cùng điểm đã duyệt ngày 24/11/2026.")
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
    qid = st.selectbox("Chọn mã câu hỏi đã chấm", ids, index=ids.index("test05"))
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
