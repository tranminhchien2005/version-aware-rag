"""Nghiệm thu giao diện Streamlit với kho thật, mô hình cục bộ và Gemini giả lập."""
import argparse
from collections import Counter, deque
from contextlib import redirect_stdout
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from time import perf_counter
from unittest.mock import patch

from src.compatibility.api_lifecycle import DOCUMENTATION_MODE
from src.core.common import ROOT, VERSIONS, empty_usage, load_config, redact
from src.generation.llm_client import LLMError, LLMReply
from src.core.pipeline import Pipeline


NOTICE = "Kiểm tra giao diện trên kho thật. Phản hồi Gemini là giả lập để nghiệm thu luồng xử lý."


def require(condition, message):
    if not condition:
        raise AssertionError(message)


class DemoClient:
    model_id = "DEMO_TEST_DOUBLE"

    def expect(self, *steps):
        self.steps = deque(steps)
        self.expected_calls = [purpose for purpose, _ in steps]
        self.calls = []

    def complete(self, system, payload, schema, purpose):
        self.calls.append(purpose)
        require(self.steps, f"Phát sinh lời gọi Gemini ngoài kịch bản ({purpose}).")
        expected, response = self.steps.popleft()
        require(purpose == expected, f"Đợi bước {expected}, ứng dụng gọi bước {purpose}.")
        usage = dict(empty_usage(), calls=1)
        if response == "503":
            raise LLMError("Lỗi dịch vụ 503 giả lập.", dict(usage, usage_complete=False), code=503, retryable=True)
        if response == "insufficient":
            data = {"status": "insufficient_evidence", "claims": []}
        elif purpose == "generate":
            source = next((item for item in payload["evidence"] if item["source_version"] == "3.11"
                           and item["url"].endswith("#tomllib.loads")), None)
            require(source is not None, "Truy xuất không đưa đoạn của tomllib.loads Python 3.11 vào ngữ cảnh.")
            data = {"status": "answer", "claims": [{"text": "Nhận định giả lập để kiểm tra giao diện.",
                     "applies_to": ["3.11"], "evidence_ids": [source["chunk_id"]]}]}
        else:
            data = {"verdicts": [{"claim_id": row["claim_id"], "label": "supported",
                                  "evidence_ids": row["evidence_ids"], "reason": "Phản hồi kiểm chứng giả lập."}
                                 for row in payload["claims"]],
                    "question_coverage": {"complete": True, "reason": "Phạm vi kiểm tra giả lập."}}
        return LLMReply(data, usage, self.model_id)


def check_render(app, *, expect_error=False):
    if app.exception:
        raise AssertionError(f"Streamlit gặp lỗi: {app.exception[0].message}")
    if expect_error:
        require(app.error, "Giao diện chưa hiển thị thông báo lỗi.")
    elif app.error:
        raise AssertionError(app.error[0].value)


def press(app, label="Tra cứu", *, expect_error=False):
    button = next((item for item in app.button if item.label == label), None)
    require(button is not None, f"Không tìm thấy nút {label}.")
    button.click().run()
    check_render(app, expect_error=expect_error)


def source_links(app):
    return Counter(item.proto.url for item in app.get("link_button"))


class DemoChecks:
    def __init__(self, timeout, log_path):
        self.timeout = timeout
        self.log_path = log_path
        self.client = DemoClient()

    def pipeline(self, *, retriever_factory=None, interaction_id=None, save_history=True, config=None):
        return Pipeline(retriever_factory, self.client, load_config() if config is None else dict(config),
                        log_path=self.log_path if save_history else None, interaction_id=interaction_id)

    def open(self, view=None):
        from streamlit.testing.v1 import AppTest

        app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=self.timeout).run()
        check_render(app)
        if view is not None:
            menu = app.sidebar.radio(key="app_view")
            require(view in menu.options, f"Không tìm thấy màn hình {view}.")
            menu.set_value(view).run()
            check_render(app)
        return app

    def startup(self):
        app = self.open()
        require(any(item.value == "Hỏi đáp tài liệu Python" for item in app.title), "Trang Hỏi đáp không mở được.")
        require(not self.log_path.exists(), "Khởi động đã tạo lượt hỏi trong nhật ký.")
        return "Trang Hỏi đáp mở được trước khi gửi câu hỏi."

    def compatibility(self):
        app = self.open("Kiểm tra tương thích")
        app.text_area[0].set_value("import random\nrandom.sample({1, 2, 3}, 2)")
        app.selectbox[0].set_value("3.10").run()
        check_render(app)
        require(not app.warning, "Python 3.10 bị báo lỗi với lời gọi random.sample dùng set.")
        app.selectbox[0].set_value("3.11").run()
        check_render(app)
        require(any("random.sample()" in item.value for item in app.warning), "Thiếu cảnh báo random.sample cho 3.11.")
        require(app.get("download_button"), "Thiếu nút tải kết quả kiểm tra tương thích.")
        return "Cảnh báo random.sample xuất hiện đúng ở Python 3.11."

    def lookup(self):
        app = self.open("Tra cứu nguồn")
        app.selectbox(key="requested_version").set_value("So sánh 3.10 và 3.11")
        for symbol, expected, missing in (("random.sample", set(VERSIONS), []), ("math.cbrt", {"3.11"}, ["3.10"])):
            app.text_area(key="question_text").set_value(symbol)
            press(app)
            result = app.session_state["source_lookup"]
            evidence = result["evidence"]
            require({row["source_version"] for row in evidence} == expected,
                    f"Nguồn của {symbol} bị thiếu hoặc sai phiên bản.")
            require(result.get("missing_versions") == missing, f"Báo sai phiên bản thiếu nguồn của {symbol}.")
            require(all(row["url"].endswith("#" + symbol) for row in evidence), f"Tra sai mục tài liệu cho {symbol}.")
            require(source_links(app) == Counter(row["url"] for row in evidence), f"Giao diện mất liên kết của {symbol}.")
        app.text_area(key="question_text").set_value("Hàm nào kiểm tra biểu thức chính quy có khớp toàn bộ chuỗi không?")
        press(app)
        evidence = app.session_state["source_lookup"]["evidence"]
        require({row["source_version"] for row in evidence if row["url"].endswith("#re.fullmatch")} == set(VERSIONS),
                "Câu hỏi mô tả thiếu định nghĩa re.fullmatch ở một trong hai phiên bản.")
        return "random.sample và câu mô tả re.fullmatch có nguồn ở cả hai bản. math.cbrt báo thiếu nguồn 3.10."

    def comparison(self):
        app = self.open("So sánh API")
        for symbol, expected in (("math.cbrt", "added"), ("inspect.getargspec", "removed"),
                                 ("sqlite3.threadsafety", "changed")):
            app.text_input[0].set_value(symbol)
            press(app, "So sánh 3.10 và 3.11")
            result = app.session_state["api_comparison"]
            require(result["status"] == expected, f"So sánh {symbol} trả về {result['status']} thay vì {expected}.")
            if expected == "changed":
                require(result["changes"], f"Thiếu đoạn khác biệt của {symbol}.")
            else:
                lifecycle = result["lifecycle"]
                require(lifecycle["version"] == "3.11" and lifecycle["evidence"], f"Thiếu mốc hoặc nguồn của {symbol}.")
                rendered = [item.value for item in app.markdown]
                require(all(any(f"[{cid}]({url})" in text for text in rendered) for cid, url in lifecycle["urls"].items()),
                        f"Thiếu liên kết xác nhận mốc thay đổi của {symbol}.")
        return "Đã kiểm tra API được thêm, API bị gỡ và API đổi hành vi."

    def documentation_answer(self):
        app = self.open()
        app.text_area(key="question_text").set_value("math.cbrt được thêm từ bản nào?")
        press(app)
        record, = app.session_state["records"]
        require(record["mode"] == DOCUMENTATION_MODE and record["status"] == "answer", "Hỏi đáp không dùng mốc từ tài liệu.")
        require(record["usage"]["calls"] == 0, "Câu hỏi mốc phiên bản đã gọi Gemini.")
        require(any(row["url"].endswith("/3.11/library/math.html#math.cbrt") for row in record["citations"]),
                "Câu trả lời math.cbrt thiếu trích dẫn Python 3.11.")
        require(any("Python 3.11" in item.value for item in app.text), "Giao diện không hiển thị mốc Python 3.11.")
        return "Hỏi đáp trả mốc math.cbrt kèm trích dẫn và dùng 0 lời gọi Gemini."

    def rag_modes(self):
        self.client.expect(("generate", "answer"), ("generate", "answer"), ("verify", "answer"))
        app = self.open()
        app.selectbox(key="requested_version").set_value("3.11")
        app.text_area(key="question_text").set_value("What does tomllib.loads return?")
        app.checkbox(key="compare_modes").check()
        press(app)
        records = app.session_state["records"]
        require([(r["mode"], r["status"]) for r in records] == [(mode, "answer") for mode in "ABC"],
                "Chạy A/B/C không hoàn thành đủ ba cấu hình.")
        _, baseline, verified = records
        require(verified["paired_b_run_id"] == baseline["run_id"] and verified["evidence"] == baseline["evidence"]
                and verified["draft_claims"] == baseline["draft_claims"], "C kiểm chứng sai bản nháp hoặc nguồn của B.")
        require(sum(source_links(app).values()) == 3, "Giao diện chưa hiển thị đủ nguồn cho ba cấu hình.")
        return "A/B/C hoàn thành, C kiểm chứng đúng bản nháp và nguồn của B."

    def retry_and_history(self):
        self.client.expect(("generate", "503"), ("generate", "insufficient"))
        app = self.open()
        question = "How does random.sample handle sets?"
        app.selectbox(key="requested_version").set_value("So sánh 3.10 và 3.11")
        app.text_area(key="question_text").set_value(question)
        press(app, expect_error=True)
        failed, = app.session_state["records"]
        require(failed["status"] == "error" and (failed.get("error") or {}).get("code") == 503,
                "Giao diện chưa nhận đúng lỗi dịch vụ 503.")
        require({row["source_version"] for row in failed["evidence"]} == set(VERSIONS), "Lỗi 503 làm mất nguồn của một phiên bản.")
        expected_urls = Counter(row["url"] for row in failed["evidence"])
        require(source_links(app) == expected_urls, "Lượt lỗi 503 chưa hiển thị đầy đủ nguồn để đối chiếu.")
        press(app, "Thử lại tạo câu trả lời")
        retried, = app.session_state["records"]
        require(retried["status"] == "insufficient_evidence" and retried["generation_retry_of"] == failed["run_id"]
                and retried["evidence"] == failed["evidence"], "Lượt thử lại không dùng đúng nguồn hoặc sai trạng thái.")
        require(source_links(app) == expected_urls, "Trạng thái thiếu bằng chứng làm mất nguồn đã tìm.")
        reopened = self.open("Lịch sử hỏi đáp")
        require(any(item.value == question for item in reopened.text), "Lịch sử không mở lại được câu hỏi vừa kiểm tra.")
        attempts_label = "Các lần đã lưu của câu hỏi này"
        attempts = next((item for item in reopened.expander if item.label == attempts_label), None)
        require(attempts is not None, "Lịch sử chưa hiển thị các lần thử đã lưu.")
        require(source_links(reopened) - source_links(attempts) == expected_urls,
                "Kết quả mới nhất trong lịch sử làm mất liên kết nguồn đã lưu.")
        selector = attempts.selectbox[0]
        failed_label = next((item for item in selector.options if "Lỗi xử lý" in item), None)
        require(failed_label is not None, "Lịch sử không còn lần lỗi 503 trước khi thử lại.")
        selector.set_value(failed_label).run()
        check_render(reopened)
        attempts = next(item for item in reopened.expander if item.label == attempts_label)
        require(source_links(attempts) == expected_urls, "Lần lỗi 503 trong lịch sử làm mất liên kết nguồn.")
        return "Lỗi 503 và lượt thử lại giữ nguyên nguồn. Phiên mới mở lại được lịch sử."


def run_acceptance(timeout):
    with TemporaryDirectory(prefix="rag-demo-") as temporary:
        checks = DemoChecks(timeout, Path(temporary) / "application.jsonl")
        cases = (("Khởi động", checks.startup), ("Kiểm tra tương thích", checks.compatibility),
                 ("Tra cứu nguồn", checks.lookup), ("So sánh API", checks.comparison),
                 ("Hỏi đáp mốc phiên bản", checks.documentation_answer), ("Hỏi đáp A/B/C", checks.rag_modes),
                 ("Lỗi dịch vụ, thử lại và lịch sử", checks.retry_and_history))
        outcomes = []
        offline = {"RAG_CLOUD_CORPUS": "0", "HF_HUB_OFFLINE": "1", "TRANSFORMERS_OFFLINE": "1"}
        with (patch.dict(os.environ, offline), patch("src.core.runtime.make_pipeline", side_effect=checks.pipeline),
              patch("src.core.runtime.GeminiClient", side_effect=AssertionError("Không dùng Gemini thật trong lượt nghiệm thu.")),
              patch("src.ui.history_ui.APPLICATION_LOG", checks.log_path), patch("src.ui.history_ui.load_environment")):
            for name, check in cases:
                started = perf_counter()
                checks.client.expect()
                try:
                    detail = check()
                    require(checks.client.calls == checks.client.expected_calls,
                            "Số lượng hoặc thứ tự các bước Gemini khác kịch bản.")
                    outcome = {"name": name, "passed": True, "detail": detail}
                except Exception as exc:
                    outcome = {"name": name, "passed": False, "detail": redact(str(exc) or type(exc).__name__)}
                outcomes.append(dict(outcome, seconds=round(perf_counter() - started, 2)))
        return outcomes


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="In báo cáo JSON để dùng trong tự động hóa.")
    parser.add_argument("--timeout", type=int, default=120, help="Số giây chờ tối đa cho mỗi thao tác Streamlit.")
    args = parser.parse_args(argv)
    if args.timeout <= 0:
        parser.error("--timeout phải là số giây dương.")
    try:
        with redirect_stdout(sys.stderr):
            outcomes = run_acceptance(args.timeout)
    except Exception as exc:
        outcomes = [{"name": "Chuẩn bị môi trường", "passed": False, "detail": redact(str(exc)), "seconds": 0}]
    passed = sum(row["passed"] for row in outcomes)
    if args.json:
        print(json.dumps({"notice": NOTICE, "passed": passed, "total": len(outcomes), "checks": outcomes},
                         ensure_ascii=False, indent=2))
    else:
        print(NOTICE)
        for row in outcomes:
            status = "ĐẠT" if row["passed"] else "LỖI"
            print(f"{status} · {row['name']} ({row['seconds']:.2f} s) · {row['detail']}")
        print(f"Đạt {passed}/{len(outcomes)} lượt kiểm tra.")
    return int(passed != len(outcomes))


if __name__ == "__main__":
    raise SystemExit(main())
