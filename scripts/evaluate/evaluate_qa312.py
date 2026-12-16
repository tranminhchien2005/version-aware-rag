"""Check source coverage and optionally collect verified answers for grading."""
import argparse
import json

from scripts.evaluate import qa312_regression
from src.core.common import load_config, load_environment, redact
from src.generation.llm_client import GeminiClient
from src.retrieval.qa312 import answer, load_library, lookup


CASES = (
    ("itertools.batched chia nhóm thế nào khi nhóm cuối thiếu phần tử?", "itertools.batched", "may be shorter"),
    ("math.isqrt trả về số nguyên nào?", "math.isqrt", "floor"),
    ("statistics.median xử lý dãy có số phần tử chẵn thế nào?", "statistics.median", "average"),
    ("Nếu văn bản sai định dạng, json.loads ném ngoại lệ nào?", "json.loads", "JSONDecodeError"),
    ("tomllib.loads trả về kiểu gì khi đọc chuỗi TOML hợp lệ?", "tomllib.loads", "dict"),
    ("Path.walk trả về những thành phần nào cho mỗi thư mục?", "pathlib.Path.walk", "dirnames"),
    ("Python 3.11 xử lý itertools.batched thế nào?", None, None),
    ("Cách tạo HTTP server bằng aiohttp?", None, None),
    ("tomllib.loads gọi parse_float với dữ liệu gì và nếu callback trả list thì sao?", "tomllib.loads", "ValueError"),
    ("json.dumps xử lý NaN thế nào khi allow_nan=False?", "json.dumps", "ValueError"),
    ("Với JSON, dumps có escape ký tự ngoài ASCII khi ensure_ascii=False không?", "json.dumps", "as-is"),
    ("Hàm loads của TOML nhận chuỗi hay tệp nhị phân?", "tomllib.loads", "str object"),
    ("So sánh math.floor và math.ceil khi làm tròn.", "math.floor", "less than or equal"),
    ("Trong 3.11, itertools.batched có sẵn không?", None, None),
)

LINKED_ANSWERS = {
    ("json.loads", "JSONDecodeError"): ("json.load", ("JSONDecodeError",)),
    ("tomllib.loads", "ValueError"): ("tomllib.load", ("parse_float", "ValueError")),
    ("json.dumps", "ValueError"): ("json.dump", ("ValueError",)),
    ("json.dumps", "as-is"): ("json.dump", ("ensure_ascii",)),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--case", action="append", type=int,
                        metavar="N", help="Chạy ca theo số thứ tự, có thể lặp.")
    parser.add_argument("--regression", action="store_true", help="Chạy bộ mô tả tiếng Việt và tham chiếu hai nguồn.")
    args = parser.parse_args()
    size = len(qa312_regression.CASES if args.regression else CASES)
    if args.case and any(not 1 <= case <= size for case in args.case):
        parser.error(f"--case cần trong khoảng 1 đến {size}.")
    pages = load_library()
    client = None
    if args.live:
        load_environment()
        client = GeminiClient(load_config())
    if args.regression:
        return evaluate_regressions(pages, client, args.case)
    passed = True
    for number, (question, symbol, fact) in enumerate(CASES, 1):
        if args.case and number not in args.case:
            continue
        evidence = lookup(question, pages)
        by_section = {item["section"]: item for item in evidence}
        linked = LINKED_ANSWERS.get((symbol, fact))
        correct = (not evidence if not symbol else bool(evidence and evidence[0]["section"] == symbol
                   and any(fact.casefold() in " ".join(item["text"].casefold().split()) for item in evidence)))
        if linked:
            correct = correct and linked[0] in by_section
        correct &= all(row["source_version"] == "3.12" and "/3.12/" in row["url"] for row in evidence)
        row = {"case": number, "question": question, "source_ok": correct, "expected_section": symbol,
               "reference_term": fact}
        passed &= correct
        if client:
            try:
                row["claims"] = answer(question, evidence, client)
                row["answer_present_as_expected"] = bool(row["claims"]) == bool(symbol)
                passed &= row["answer_present_as_expected"]
                if linked:
                    related, terms = linked
                    required = {by_section[name]["chunk_id"] for name in (symbol, related) if name in by_section}
                    row["linked_answer_ok"] = len(required) == 2 and all(
                        any(term in claim["text"] and required <= set(claim["evidence_ids"]) for claim in row["claims"])
                        for term in terms)
                    passed &= row["linked_answer_ok"]
            except Exception as exc:
                row["error"] = redact(str(exc))
                passed = False
        print(json.dumps(row, ensure_ascii=False), flush=True)
    return int(not passed)


def evaluate_regressions(pages, client, selected):
    passed = True
    for number, case in enumerate(qa312_regression.CASES, 1):
        if selected and number not in selected:
            continue
        evidence = lookup(case.question, pages)
        row = {"case": number, "name": case.name, "question": case.question}
        row.update(qa312_regression.score(case, evidence))
        if client:
            try:
                claims = answer(case.question, evidence, client)
                row.update(qa312_regression.score(case, evidence, claims))
                row["claims"] = claims
            except Exception as exc:
                row["error"] = redact(str(exc))
                passed = False
        passed &= all(value for key, value in row.items() if key.endswith("_ok"))
        print(json.dumps(row, ensure_ascii=False), flush=True)
    return int(not passed)


if __name__ == "__main__":
    raise SystemExit(main())
