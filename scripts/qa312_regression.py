"""Development cases for descriptive retrieval and claims that combine sources."""
from dataclasses import dataclass
import re
import unicodedata


@dataclass(frozen=True)
class Fact:
    label: str
    pattern: str
    sections: tuple[str, ...]


@dataclass(frozen=True)
class Case:
    name: str
    question: str
    primary: str | None
    facts: tuple[Fact, ...] = ()
    rejected: tuple[str, ...] = ()


TOML = ("tomllib.loads", "tomllib.load")
JSON = ("json.dumps", "json.dump")
FLOAT_INPUT = Fact("callback nhận chuỗi biểu diễn số thực", r"chuỗi|\bstr\b", TOML)
FLOAT_ERROR = Fact("callback trả list hoặc dict gây ValueError", r"\bValueError\b", TOML)
STRICT_NAN = Fact("NaN hoặc vô cực gây ValueError", r"\bValueError\b", JSON)
KEEP_UNICODE = Fact("ký tự được giữ nguyên", r"giữ nguyên|nguyên trạng|không (?:bị |được )?(?:escape|thoát|mã hóa)", JSON)
ASCII_OPTION = Fact("ensure_ascii=False", r"ensure_ascii[^\n]{0,24}\bfalse\b", JSON)
TEXT_ONLY = Fact("nhận chuỗi", r"chuỗi|\bstr\b", TOML[:1])

CASES = (
    Case("batch-iterable", "Làm sao chia iterable thành từng nhóm?", "itertools.batched",
         (Fact("dùng batched", r"\bbatched\b", ("itertools.batched",)),)),
    Case("batch-tail", "Cắt dãy thành từng lô 4 phần tử thì nhóm cuối có thể ngắn hơn không?", "itertools.batched",
         (Fact("nhóm cuối có thể ngắn hơn", r"ngắn hơn|ít hơn|nhỏ hơn", ("itertools.batched",)),)),
    Case("median-even", "Tính trung vị khi số phần tử chẵn thì làm gì với hai giá trị giữa?", "statistics.median",
         (Fact("lấy trung bình", r"trung bình", ("statistics.median",)),)),
    Case("integer-root", "Hàm nào lấy phần nguyên của căn bậc hai?", "math.isqrt",
         (Fact("dùng isqrt", r"\bisqrt\b", ("math.isqrt",)),)),
    Case("toml-callback-list", "Khi đọc chuỗi TOML, callback xử lý số thực nhận gì và trả list được không?",
         TOML[0], (FLOAT_INPUT, FLOAT_ERROR)),
    Case("toml-callback-dict", "Nếu callback parse_float của tomllib.loads trả dict, Python báo lỗi gì?",
         TOML[0], (FLOAT_ERROR,)),
    Case("toml-callback-decimal", "Đọc chuỗi TOML và dùng Decimal cho số thập phân bằng cách nào?",
         TOML[0], (Fact("truyền Decimal vào parse_float", r"parse_float[^\n]{0,80}decimal|decimal[^\n]{0,80}parse_float", TOML),)),
    Case("json-unicode-vi", "Làm sao giữ nguyên chữ có dấu khi xuất JSON?", JSON[0], (ASCII_OPTION,)),
    Case("json-unicode-explicit", "Với json.dumps, đặt ensure_ascii=False thì ký tự ngoài ASCII có bị escape không?",
         JSON[0], (KEEP_UNICODE,)),
    Case("json-unicode-file", "Ghi JSON ra tệp và giữ nguyên tiếng Việt thì đặt tùy chọn nào?",
         JSON[1], (Fact("dùng ensure_ascii=False với dump", ASCII_OPTION.pattern, JSON[1:]),)),
    Case("json-nan-description", "Khi xuất JSON, dùng tùy chọn nào để từ chối NaN?",
         JSON[0], (Fact("dùng allow_nan=False", r"allow_nan[^\n]{0,20}\bfalse\b", JSON),)),
    Case("json-nan-explicit", "json.dumps(allow_nan=False) gặp số vô cực sẽ ném lỗi gì?",
         JSON[0], (STRICT_NAN,)),
    Case("toml-input-control", "Có phải tomllib.loads yêu cầu tệp nhị phân giống tomllib.load không?",
         TOML[0], (TEXT_ONLY, Fact("phân biệt đầu vào", r"(?:không (?:yêu cầu|nhận|cần)|thay vì|còn|trong khi)", TOML[:1])),
         (r"\btomllib\.loads(?:\(\))? (?:chỉ )?(?:yêu cầu|nhận|đọc|cần) (?:một )?"
          r"(?:đối tượng )?(?:tệp|file|tập tin) nhị phân",)),
    Case("json-output-control", "json.dumps ghi thẳng ra tệp hay trả về chuỗi?",
         JSON[0], (Fact("trả về chuỗi", r"trả về[^.]{0,40}(?:chuỗi|\bstr\b)", JSON[:1]),),
         (r"\bjson\.dumps(?:\(\))? ghi (?:thẳng |trực tiếp )?(?:vào|ra) (?:một )?(?:tệp|file|tập tin)",)),
    Case("older-version", "Trong Python 3.11, làm sao chia iterable thành từng nhóm?", None),
    Case("ambiguous-operation", "Có cách nào gom nhóm không?", None),
)


def score(case, evidence, claims=None):
    """Score retrieval and coverage separately from citations for each expected fact."""
    by_section = {row["section"]: row for row in evidence}
    required = {section for fact in case.facts for section in fact.sections}
    source_ok = (bool(evidence) and evidence[0]["section"] == case.primary and required <= by_section.keys()
                 if case.primary else not evidence)
    source_ok &= all(row["source_version"] == "3.12" and "/3.12/" in row["url"] for row in evidence)
    result = {"source_ok": source_ok, "source_sections": [row["section"] for row in evidence]}
    if claims is None:
        return result

    checks = []
    for fact in case.facts:
        matches = [claim for claim in claims if re.search(
            fact.pattern, unicodedata.normalize("NFC", claim["text"]), re.I)]
        ids = {by_section[section]["chunk_id"] for section in fact.sections if section in by_section}
        checks.append({"fact": fact.label, "covered": bool(matches),
                       "cited": len(ids) == len(fact.sections)
                       and any(ids <= set(claim["evidence_ids"]) for claim in matches)})
    scope_ok = not any(re.search(pattern, claim["text"], re.I) for pattern in case.rejected for claim in claims)
    result.update(coverage_ok=bool(claims) == bool(case.primary) and all(check["covered"] for check in checks),
                  citations_ok=all(check["cited"] for check in checks),
                  scope_ok=scope_ok,
                  facts=checks)
    return result
