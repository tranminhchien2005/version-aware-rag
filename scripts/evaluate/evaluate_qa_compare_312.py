"""Exercise the Python 3.11–3.12 comparison questions and version-specific claims."""
import argparse
import json
import re

from src.core.common import DataError, load_config, load_environment, redact
from src.generation.llm_client import GeminiClient
from src.compatibility.qa_compare_312 import VERSIONS, answer_comparison, comparison_topic, lookup_comparison
from src.core.version_policy import valid_source_url


CASES = (
    ("pathlib.Path.glob", "Path.glob có nhận case_sensitive trong Python 3.11 và 3.12 không?",
     ("path.glob(pattern)", "parameter was added"),
     (r"không (?:có|nhận|chấp nhận|hỗ trợ)|chưa", r"case_sensitive")),
    ("pathlib.Path.glob", "So sánh 3.11 và 3.12 khi gọi Path.glob('*.py', case_sensitive=False).",
     ("path.glob(pattern)", "true or false"),
     (r"không (?:có|nhận|chấp nhận|hỗ trợ)|chưa|TypeError", r"không phân biệt|case.insensitive")),
    ("random.randrange", "So sánh random.randrange(10.0) ở Python 3.11 và 3.12. Bản nào đổi kiểu và bản nào báo lỗi?",
     ("losslessly converted", "now raise a typeerror"),
     (r"chuyển[^.!?]{0,60}\b10\b", r"\bTypeError\b")),
    ("random.randrange", "randrange(10.5) ném ngoại lệ gì trong Python 3.11 và 3.12?",
     ("changed from valueerror to typeerror", "automatic conversion of non-integer types"),
     (r"^(?!.*(?:có thể|có lẽ)[^.;!?]*ValueError).*\bValueError\b", r"\bTypeError\b")),
    ("configparser.SafeConfigParser", "SafeConfigParser còn dùng được trong Python 3.11 và 3.12 không?",
     ("will be removed", "no longer has a safeconfigparser class"),
     (r"còn (?:dùng|có|tồn tại)|vẫn|deprecated|lỗi thời", r"đã (?:bị )?(?:gỡ|loại bỏ)|không còn")),
    ("configparser.SafeConfigParser", "configparser.SafeConfigParser thay đổi thế nào từ Python 3.11 sang 3.12 "
                                      "và dùng lớp nào khi nâng cấp?",
     ("will be removed", "shorter configparser name"),
     (r"deprecated|lỗi thời|khuyến (?:nghị|khích)|sẽ (?:bị )?(?:gỡ|loại bỏ)", r"\bConfigParser\b")),
    ("pathlib.Path.rglob", "Path.rglob nhận case_sensitive=False khác thế nào giữa Python 3.11 và 3.12?",
     ("path.rglob(pattern)", "the case_sensitive parameter was added"),
     (r"không (?:có|nhận|chấp nhận|hỗ trợ)|chưa|TypeError", r"không phân biệt|case.insensitive")),
    (None, "SafeConfigParser trong Python 3.10 và 3.12?", (), ()),
    (None, "So sánh Path.glob với random.randrange ở 3.11 và 3.12.", (), ()),
    ("asynchat", "Nâng từ Python 3.11 lên 3.12 thì thay mô-đun asynchat bằng gì?",
     ("asynchat module is deprecated", "use asyncio instead"),
     (r"deprecated|lỗi thời|vẫn|còn", r"\basyncio\b")),
    ("asyncore", "Mô-đun xử lý vòng lặp socket bất đồng bộ cũ còn dùng được khi nâng từ Python 3.11 lên 3.12 không?",
     ("asyncore module is deprecated", "these two modules have been removed"),
     (r"deprecated|lỗi thời|vẫn|còn", r"đã (?:bị )?(?:loại bỏ|gỡ|xóa)|không còn")),
    ("imp", "Nâng lên Python 3.12 thì thay imp bằng gì?",
     ("deprecated in favor of importlib", "the imp module has been removed"),
     (r"\bimp\b", r"\bimportlib\b")),
    ("imp", "imp.find_module trong Python 3.11 nên đổi sang API nào khi lên Python 3.12?",
     ("the imp module is deprecated", "imp.find_module() importlib.util.find_spec()"),
     (r"\bimp\b", r"\bimportlib\.util\.find_spec\b")),
    ("imp", "Mô-đun nhập mô-đun đời cũ trước importlib còn dùng được ở 3.12 không?",
     ("the imp module is deprecated", "the imp module has been removed"),
     (r"deprecated|lỗi thời|vẫn|còn", r"đã (?:bị )?(?:loại bỏ|gỡ|xóa)|không còn")),
    ("importlib.abc.Finder", "Khi chuyển từ Python 3.11 lên 3.12, lớp cơ sở finder của importlib.abc "
                             "dùng lớp nào trong hệ import dựa trên đường dẫn?",
     ("use metapathfinder or pathentryfinder instead", "have been removed"),
     (r"\bfinder\b", r"\bPathEntryFinder\b")),
    ("pkgutil.ImpImporter", "Lớp pkgutil tìm mô-đun bằng thuật toán import cổ điển bị gỡ khi nâng Python. "
                             "Nếu cần tìm mô-đun trên hệ thống tệp thì tham khảo lớp nào?",
     ("pep 302 finder that wraps", "have been removed"),
     (r"\bImpImporter\b", r"\bFileFinder\b")),
    ("pkgutil.ImpLoader", "Nếu đang dùng pkgutil.ImpLoader trong Python 3.11 để nạp tệp mã nguồn Python, "
                           "có thể tham khảo loader nào ở 3.12?",
     ("loader that wraps", "have been removed"),
     (r"\bImpLoader\b", r"\bSourceFileLoader\b")),
    ("pathlib.Path.rglob", "Khi tìm tệp theo mẫu trong các thư mục con, tôi muốn giữ phân biệt hoa thường. "
                           "Python 3.11 và 3.12 khác nhau thế nào?",
     ("path.rglob(pattern)", "platform-specific casing rules"),
     (r"chưa|không (?:có|nhận|hỗ trợ)", r"case_sensitive[^.!?]{0,40}\bTrue\b|\bTrue\b[^.!?]{0,40}case_sensitive")),
    (None, "Mô-đun cũ của Python thì thay bằng gì?", (), ()),
    (None, "Tìm và nạp mô-đun kiểu cũ của pkgutil bằng gì?", (), ()),
)


_MIGRATION_REFERENCES = {
    "importlib.abc.Finder": "importlib.abc.PathEntryFinder",
    "pkgutil.ImpImporter": "importlib.machinery.FileFinder",
    "pkgutil.ImpLoader": "importlib.machinery.SourceFileLoader",
}


def score_answers(claims, comparison, patterns):
    sources = comparison["sources"]
    references = comparison["references"]
    coverage = {}
    citations = {}
    for version, pattern in zip(VERSIONS, patterns, strict=True):
        scoped = [claim for claim in claims if claim["applies_to"] == [version]]
        matching = [claim for claim in scoped if re.search(pattern, claim["text"], re.I)]
        coverage[version] = bool(matching)
        primary = sources[version]["chunk_id"]
        allowed = {primary} | {ref["chunk_id"] for ref in references if ref["source_version"] == version}
        citations[version] = (any(primary in claim["evidence_ids"] for claim in scoped)
                              and all(set(claim["evidence_ids"]) <= allowed for claim in scoped))
        if version == "3.12" and (anchor := _MIGRATION_REFERENCES.get(comparison["symbol"])):
            ids = {ref["chunk_id"] for ref in references if ref["url"].endswith("#" + anchor)}
            citations[version] &= any(ids.intersection(claim["evidence_ids"]) for claim in matching)
    return coverage, citations


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--case", action="append", type=int, choices=range(1, len(CASES) + 1), metavar="N")
    args = parser.parse_args()
    client = None
    if args.live:
        load_environment()
        client = GeminiClient(load_config())
    passed = True
    for number, (symbol, question, markers, patterns) in enumerate(CASES, 1):
        if args.case and number not in args.case:
            continue
        row = {"case": number, "question": question, "expected_api": symbol}
        if symbol is None:
            try:
                comparison_topic(question)
            except DataError:
                row["rejected_as_expected"] = True
            else:
                row["rejected_as_expected"] = False
                passed = False
        else:
            try:
                result = lookup_comparison(question)
                sources = result["sources"]
                row["source_ok"] = result["symbol"] == symbol and all(
                    sources[version]["source_version"] == version
                    and valid_source_url(sources[version]["url"], version)
                    and marker in " ".join(sources[version]["text"].casefold().split())
                    for version, marker in zip(VERSIONS, markers, strict=True))
                if anchor := _MIGRATION_REFERENCES.get(symbol):
                    row["source_ok"] &= any(ref["url"].endswith("#" + anchor) and ref["source_version"] == "3.12"
                                            and valid_source_url(ref["url"], "3.12") for ref in result["references"])
                passed &= row["source_ok"]
                if client:
                    claims = answer_comparison(question, result, client)
                    coverage, citations = score_answers(claims, result, patterns)
                    row.update(claims=claims, coverage=coverage, citations=citations)
                    passed &= all(coverage.values()) and all(citations.values())
            except Exception as exc:
                row["error"] = redact(str(exc))
                passed = False
        print(json.dumps(row, ensure_ascii=False), flush=True)
    return int(not passed)


if __name__ == "__main__":
    raise SystemExit(main())
