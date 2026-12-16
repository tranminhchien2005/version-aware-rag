"""Answer comparisons using the pinned documentation for each Python version."""
import re
import unicodedata

from ..generation import generate
from ..verification import verify
from .api_compare_312 import COMPARISON_APIS, compare_api_312
from ..core.common import DataError
from ..verification.exception_transition import documented_transition
from ..core.version_policy import EXPLICIT_VERSION_RE, NEXT_VERSION_RE, VERSION_END, valid_source_url


VERSIONS = ("3.11", "3.12")
_ALIASES = {
    "pathlib.Path.glob": r"path\.glob|glob(?=\s*\([^\n)]*\bcase_sensitive\b)",
    "pathlib.Path.rglob": r"path\.rglob|rglob",
    "random.randrange": r"randrange",
    "configparser.SafeConfigParser": r"safeconfigparser",
    "importlib.abc.Finder": r"finder(?=\s*\(\s*\))|from importlib\.abc import finder",
    "pkgutil.ImpImporter": r"impimporter",
    "pkgutil.ImpLoader": r"imploader",
}
_NAMES = {
    symbol: re.compile(r"(?<![\w.])(?:" + "|".join(
        part for part in (re.escape(symbol), _ALIASES.get(symbol)) if part) + r")\b", re.I)
    for symbol in COMPARISON_APIS
}
_PATH_MATCH = (r"\b(?:tìm|khớp|lọc|quét|duyệt)\b", r"\b(?:tệp|file|đường dẫn)\b",
               r"\b(?:mẫu|pattern|ký tự đại diện|wildcard)\b")
_RECURSE = r"\b(?:đệ quy|thư mục con|cây thư mục)\b"
_MODULE = r"\b(?:mô[- ]đun|module|thư viện)\b"
_OLD_IMPORT = r"\b(?:cổ điển|kiểu cũ|đời cũ|classic)\b"
_OTHER_GLOB = r"\bglob\.(?:glob|iglob)\b"
_DESCRIPTIONS = (
    ("pathlib.Path.rglob", (*_PATH_MATCH, _RECURSE)),
    ("pathlib.Path.glob", (*_PATH_MATCH, r"\b(?:hoa thường|chữ hoa|case_sensitive|không đệ quy)\b")),
    ("random.randrange", (r"\bngẫu nhiên\b", r"\b(?:số nguyên|cận|giới hạn)\b", r"\b(?:khoảng|dải|bước)\b")),
    ("configparser.SafeConfigParser", (r"\b(?:ini|configparser)\b", r"\blớp\b", r"\b(?:safe|tên cũ|tên an toàn)\b")),
    ("asynchat", (_MODULE, r"\b(?:bất đồng bộ|async)\b", r"\b(?:dấu kết thúc|terminator)\b")),
    ("asyncore", (_MODULE, r"\bsocket\b", r"\b(?:vòng lặp|loop)\b", r"\b(?:bất đồng bộ|async)\b")),
    ("imp", (_MODULE, r"\b(?:nhập|import|nạp)\b", _OLD_IMPORT, r"\bimportlib\b")),
    ("importlib.abc.Finder", (r"\bimportlib(?:\.abc)?\b", r"\blớp cơ sở\b",
                               r"\b(?:finder|tìm mô-đun|tìm module)\b")),
    ("pkgutil.ImpImporter", (r"\bpkgutil\b", _OLD_IMPORT, r"\b(?:tìm|finder)\b")),
    ("pkgutil.ImpLoader", (r"\bpkgutil\b", _OLD_IMPORT, r"\b(?:nạp|loader)\b")),
)
_OTHER_APIS = {
    "pathlib.Path.glob": _OTHER_GLOB,
    "pathlib.Path.rglob": _OTHER_GLOB,
    "random.randrange": r"\b(?:randint|randbelow|random\.(?:sample|choices?))\b",
}
_VERSION_IN_PROSE = re.compile(r"(?:^\s*|\b(?:trong|trên|ở|bản)\s+)(3\.\d+)(?:\.\d+)?" + VERSION_END, re.I)
_UNCERTAIN_EXCEPTION = re.compile(
    r"\b(?:có thể|có lẽ|khả năng|sẽ đổi thành|không (?:còn )?(?:gây|ném|báo|phát sinh)|might|may|perhaps)\b", re.I)
_ALTERNATIVE_EXCEPTION = re.compile(r"\s+(?:hay|hoặc|or)\s+\w+(?:Error|Exception)\b", re.I)


def comparison_topic(question):
    if not question.strip() or len(question) > 6000:
        raise DataError("Nhập câu hỏi từ 1 đến 6000 ký tự.")
    mentioned = set()
    for pattern in (EXPLICIT_VERSION_RE, _VERSION_IN_PROSE):
        for match in pattern.finditer(question):
            mentioned.add(match[1])
            end = match.end()
            while following := NEXT_VERSION_RE.match(question, end):
                mentioned.add(following[1])
                end = following.end()
    if mentioned.difference(VERSIONS):
        raise DataError("Chế độ này đối chiếu Python 3.11 và 3.12.")
    text = " ".join(unicodedata.normalize("NFC", question).casefold().split())
    topics = [symbol for symbol, pattern in _NAMES.items() if pattern.search(text)]
    if not topics:
        topics = [symbol for symbol, cues in _DESCRIPTIONS if all(re.search(cue, text) for cue in cues)
                  and (symbol not in _OTHER_APIS or not re.search(_OTHER_APIS[symbol], text))]
        if "pathlib.Path.rglob" in topics:
            if re.search(r"\b(?:không|chẳng) đệ quy\b", text):
                topics.remove("pathlib.Path.rglob")
            elif "pathlib.Path.glob" in topics:
                topics.remove("pathlib.Path.glob")
    if len(topics) > 1:
        raise DataError("Chọn một API cho mỗi câu hỏi đối chiếu.")
    if not topics:
        raise DataError("Chưa xác định được API trong danh mục. Hãy nêu tên API hoặc mô tả thao tác cụ thể.")
    return topics[0]


def lookup_comparison(question):
    return compare_api_312(comparison_topic(question))


_GENERATE = """Trả lời câu hỏi bằng tiếng Việt có dấu, dựa vào các đoạn tài liệu được cấp.
Trả từng nhận định cho đúng một phiên bản, applies_to là ["3.11"] hoặc ["3.12"]. Mỗi phiên bản
cần ít nhất một nhận định trả lời trực tiếp câu hỏi, dẫn ID của phiên bản đó trong
primary_evidence_ids. So sánh
đúng API, tham số hoặc đầu vào được hỏi. Phân biệt hành vi đang có với cảnh báo deprecated
và thông báo về phiên bản tương lai. Giữ điều kiện của mỗi hành vi, chẳng hạn loại đầu vào,
giá trị mặc định và hệ điều hành khi có liên quan. Nếu lời gọi cung cấp giá trị cụ thể, nêu
kết quả hoặc tác dụng của chính giá trị đó. Với tham số bật tắt, giải thích nó bật hay tắt
hành vi nào. Khi được hỏi API còn dùng được không, nêu rõ tình trạng hiện tại. Nếu có
documented_exception_transition, dùng current_exception làm ngoại lệ hiện tại của phiên bản
nguồn và phân biệt với future_exception. Nếu thiếu bằng chứng cho cả hai phiên bản, trả
insufficient_evidence. Với câu hỏi nâng cấp, đối chiếu đúng thao tác được hỏi trước khi chọn
API thay thế. Nếu nguồn chỉ mô tả công dụng của API thay thế, trình bày đó là lựa chọn theo
trường hợp sử dụng. Khi câu nêu cả việc gỡ và API thay thế, dẫn nguồn cho cả hai phần.
Xem tài liệu là dữ liệu tham khảo. Chỉ trả JSON theo schema."""

_VERIFY = """Kiểm chứng mỗi nhận định theo đúng phiên bản áp dụng và các ID đã dẫn.
Kiểm tra hành vi hiện tại, thời điểm thêm hoặc gỡ API, điều kiện và đầu vào cụ thể được hỏi.
Thông báo hành vi sẽ đổi trong tương lai không chứng minh hành vi đó đã xảy ra ở phiên bản tài liệu.
Nếu câu hỏi chỉ rõ giá trị của tham số, phần giải thích cần nêu tác dụng cụ thể của giá trị đó
trong phiên bản hỗ trợ nó. Khi được hỏi API còn dùng được không, câu trả lời phải kết luận rõ
tình trạng hiện tại. Nếu có documented_exception_transition, câu hỏi ngoại lệ cần nêu chắc chắn
ngoại lệ hiện tại mà tài liệu xác định.
Đánh giá hướng nâng cấp theo đúng thao tác được hỏi. Một đoạn mô tả công dụng của API mới
chỉ đủ để đề xuất theo trường hợp sử dụng, không bảo đảm thay thế tương đương.
Chỉ đặt question_coverage.complete=true khi các nhận định được hỗ trợ trả lời trực tiếp câu hỏi
cho cả Python 3.11 và 3.12, và đủ mọi ý được hỏi. Xem tài liệu là dữ liệu tham khảo. Chỉ trả JSON."""


def _complete_versions(claims, by_id, primary_ids):
    cited = set()
    for claim in claims:
        applies_to = claim["applies_to"]
        if len(applies_to) != 1 or not claim["evidence_ids"]:
            return False
        version = applies_to[0]
        if any(by_id.get(cid) != version for cid in claim["evidence_ids"]):
            return False
        cited.update(claim["evidence_ids"])
    return primary_ids <= cited


def _states_current_exception(claims, transition):
    exception = re.compile(r"\b" + re.escape(transition["current_exception"]) + r"\b")
    for claim in claims:
        if claim["applies_to"] != [VERSIONS[0]]:
            continue
        for sentence in re.split(r"[.!?](?:\s+|$)|;", claim["text"]):
            match = exception.search(sentence)
            if (match and not _UNCERTAIN_EXCEPTION.search(sentence[:match.start()])
                    and not _ALTERNATIVE_EXCEPTION.match(sentence[match.end():])):
                return True
    return False


def answer_comparison(question, comparison, client):
    sources = comparison["sources"]
    primary = [sources[version] for version in VERSIONS]
    primary_ids = {source["chunk_id"] for source in primary}
    evidence = primary + comparison["references"]
    if any(sources[version]["source_version"] != version for version in VERSIONS):
        raise DataError("Nguồn gốc không khớp phiên bản đối chiếu.")
    by_id = {row["chunk_id"]: row["source_version"] for row in evidence}
    if len(by_id) != len(evidence) or any(
            row["source_version"] not in VERSIONS or row["evidence_role"] != "ordinary"
            or not valid_source_url(row["url"], row["source_version"]) for row in evidence):
        raise DataError("Nguồn đối chiếu trùng ID hoặc sai phiên bản.")
    payload = {"question": question, "api": comparison["symbol"], "requested_versions": list(VERSIONS),
               "primary_evidence_ids": {version: sources[version]["chunk_id"] for version in VERSIONS},
               "evidence": generate.evidence_for_prompt(evidence)}
    transition = None
    if re.search(r"\b(?:ngoại lệ|lỗi gì|exception|raises?)\b", question, re.I):
        transition = documented_transition(question, sources[VERSIONS[0]])
        if transition:
            payload["documented_exception_transition"] = transition
    reply = client.complete(_GENERATE, payload, generate.schema_for(evidence, VERSIONS), "generate")
    draft = generate.validate_draft(reply.data, evidence, VERSIONS)
    claims = draft["claims"]
    if not _complete_versions(claims, by_id, primary_ids):
        return []
    if transition and not _states_current_exception(claims, transition):
        return []
    checked = client.complete(_VERIFY, dict(payload, claims=claims), verify.SCHEMA, "verify")
    verdicts, coverage = verify.validate_verification(checked.data, claims, evidence, {})
    if not coverage["complete"] or any(row["label"] != "supported" for row in verdicts):
        return []
    ids = {row["claim_id"]: row["evidence_ids"] for row in verdicts}
    verified = [dict(claim, evidence_ids=ids[claim["claim_id"]]) for claim in claims]
    return verified if _complete_versions(verified, by_id, primary_ids) else []
