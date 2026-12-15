"""Extract English search terms from Vietnamese descriptions of Python behavior."""

import re
import unicodedata


QUERY_EXPANSION_CONFIG = "retrieval_query_expansion"
VI_TECHNICAL_TERMS = "vi_technical_v1"
VI_API_HINTS = "vi_technical_v2"
VI_HYBRID = "vi_hybrid_v1"
VI_HYBRID_V2 = "vi_hybrid_v2"
VI_HYBRID_FACTS = "vi_hybrid_facts_v1"
VI_DISCOVERY = "vi_discovery_v1"
VI_E5 = "vi_discovery_e5_v1"
VI_E5_FALLBACK = "vi_e5_fallback_v1"
VI_COVERAGE = "vi_api_coverage_v1"
VI_CONTIGUOUS = "vi_contiguous_v1"
VI_ACCENTS = "vi_accents_v1"
VI_ACCENTS_HYBRID = "vi_accents_hybrid_v1"
VI_BEHAVIOR = "vi_api_behavior_v1"
VI_DETAIL = "vi_api_detail_v1"
VI_SPARSE = "vi_api_sparse_v1"
VI_FUSION = "vi_api_fusion_v1"
VI_RERANK = "vi_passage_rerank_v1"
VI_CROSS = "vi_cross_encoder_v1"
VI_TRANSLATE = "vi_translate_v1"
VI_HYBRID_CONTEXT = "vi_hybrid_context_v1"
VI_SECTION_COMPARE = "vi_section_compare_v1"
VI_DEFINITION_COMPARE = "vi_definition_compare_v1"
VI_TYPED_COMPARE = "vi_definition_compare_v2"


_DEFINITION_PHRASES = {
    "lớn nhất": "largest", "nhỏ nhất": "smallest", "không vượt quá": "less than or equal",
    "lớn hơn hoặc bằng": "greater than or equal", "bắt đầu bằng": "starts with",
    "kết thúc bằng": "ends with", "sang chữ": "converted to", "chuyển thành": "converted to",
    "kiểm tra": "return true", "phân biệt hoa thường": "cased characters",
}


def definition_terms(clause):
    text = _normalized(clause)
    terms = list(english_keyword_terms(text))
    terms.extend(term for phrase, term in _DEFINITION_PHRASES.items() if phrase in text)
    return tuple(dict.fromkeys(terms))


def operation_cues(clause, question):
    """Return the operation phrase and preferred API family for one comparison arm."""
    text = _normalized(clause)
    if "căn bậc hai" in text:
        if "phần nguyên" in text or "căn nguyên" in text:
            return "integer square root", "math"
        if "số thực" in text:
            return "square root", "math"
        return "square root", ""
    if re.search(r"\b(?:căn|canh)\b", text) and any(word in text for word in ("độ rộng", "đệm", "căn lề")):
        def sequence_type(words):
            for cue, family in (("bytearray", "bytearray"), ("byte", "bytes"), ("chuỗi", "str")):
                if cue in words:
                    return family
            return ""

        owner = sequence_type(text) or sequence_type(_normalized(question))
        for side, phrase in (("trái", "left justified"), ("phải", "right justified")):
            if side in text:
                return phrase, owner
    return "", ""


def comparison_clauses(question):
    body = _normalized(question)
    if not re.search(r"\b(?:còn|trong khi|so với|khác nhau)\b|^phân biệt\b", body):
        return []
    parts = re.split(r"\s*[,;?]?\s+\b(?:còn|trong khi|so với)\b\s+|[.?;]\s+", body)
    return [part.strip(" ,?.") for part in parts if len(part.split()) >= 3][:2]


def text_codec_pair(clauses):
    """Recognize opposite conversions only when each clause identifies both types."""
    text_type = r"(?:chuỗi(?: văn bản)?|văn bản|str)"
    binary_type = r"(?:dãy byte|bytes?)"
    direction = r"\s+(?:sang|thành|ra)\s+"
    operations = (
        (rf"\bmã (?:hóa|hoá)\s+{text_type}{direction}{binary_type}\b", "str.encode"),
        (rf"\bgiải mã\s+{binary_type}{direction}{text_type}\b", "bytes.decode"),
    )
    pair = [next((symbol for pattern, symbol in operations if re.search(pattern, part)), None)
            for part in clauses]
    return pair if set(pair) == {"str.encode", "bytes.decode"} and len(pair) == 2 else []


# Each pair describes opposite or complementary operations. Both descriptions
# must match distinct clauses before either can override an ambiguous bare name.
_UNIT_CHANGE = r"\s+(?:(?:cần|muốn)\s+)?(?:chuyển\s+|đổi\s+|biểu diễn\s+)?(?:sang|ra|thành|bằng)\s+(?:đơn vị\s+)?"
_COMPARISON_PAIRS = (
    (("math.degrees", rf"\b(?:radian|rad){_UNIT_CHANGE}độ\b"),
     ("math.radians", rf"\bđộ{_UNIT_CHANGE}(?:radian|rad)\b")),
    (("math.sin", r"\b(?:tính|lấy|tìm)\s+(?:giá trị\s+)?sin\b"),
     ("math.asin", r"\b(?:arcsin|sin nghịch đảo|(?:giá trị|biết) sin.{0,30}(?:tìm|suy ra) góc|góc.{0,20}biết sin)\b")),
    (("math.exp", r"\be\s*(?:\^|(?:lũy thừa|luỹ thừa|mũ)\b)"),
     ("math.log", r"\b(?:logarit|lôgarit|log)\s+(?:tự nhiên|cơ số e)\b")),
    (("os.path.basename", r"\b(?:phần tên cuối|tên (?:tệp|file) cuối|thành phần cuối)\b"),
     ("os.path.dirname", r"\b(?:phần thư mục|tên thư mục chứa|thư mục chứa tệp)\b")),
)


def comparison_api_pair(clauses):
    if len(clauses) != 2:
        return []
    codec = text_codec_pair(clauses)
    if codec:
        return codec
    for pair in _COMPARISON_PAIRS:
        if pair[0][0].startswith("os.path.") and not any("đường dẫn" in part for part in clauses):
            continue
        matches = [[symbol for symbol, pattern in pair if re.search(pattern, part)] for part in clauses]
        if all(len(hit) == 1 for hit in matches) and matches[0] != matches[1]:
            return [hit[0] for hit in matches]
    return []


def clause_api_hints(clause):
    _, hints = expand_vietnamese_query(clause, api_hints=True)
    if hints:
        return hints
    if not re.search(r"\b(?:bỏ|gỡ|xóa|xoá|loại bỏ)\b", clause):
        return ()
    for edge, literal, strip in ((r"đầu|tiền tố|mở đầu", "str.removeprefix", "str.lstrip"),
                                 (r"cuối|hậu tố|kết thúc", "str.removesuffix", "str.rstrip")):
        if re.search(r"\b(?:" + edge + r")\b", clause):
            if re.search(r"\b(?:tập|nhóm) (?:các )?k[ýí] tự\b", clause):
                return (strip,)
            if re.search(r"\b(?:cụm|tiền tố|hậu tố)\b", clause):
                return (literal,)
    return ()


# Require independent cues for both the subject and the requested behavior.
# Multiple matches are ambiguous and stay on the general retrieval path.
_DESCRIBED_SECTIONS = (
    ("collections.deque.rotate", (r"hàng đợi hai đầu", r"xoay|quay vòng")),
    ("itertools.groupby", (r"gom|nhóm", r"liền nhau|liên tiếp", r"khóa|khoá")),
    ("pathlib.Path.resolve", (r"đường dẫn", r"tuyệt đối", r"liên kết mềm|liên kết tượng trưng")),
    ("shutil.copytree", (r"chép|sao chép", r"cây thư mục", r"đích")),
    ("csv.DictReader", (r"\bcsv\b", r"tên cột|tiêu đề", r"dòng|bản ghi")),
    ("collections.Counter", (r"ánh xạ|bộ đếm", r"số lần xuất hiện|tần suất", r"phần tử")),
    ("statistics.median", (r"giá trị (?:ở )?giữa|trung vị", r"số phần tử chẵn|hai giá trị giữa")),
    ("contextlib.nullcontext", (r"ngữ cảnh", r"quản lý rỗng|không có tài nguyên")),
    ("functools.partial", (r"đặt trước|tạo sẵn", r"đối số vị trí", r"tham số|từ khóa")),
    ("operator.itemgetter", (r"tạo sẵn|tạo hàm", r"phần tử", r"theo vị trí|nhiều vị trí")),
    ("bytes.hex", (r"mỗi byte", r"hệ 16|thập lục phân", r"phân cách")),
    ("binascii.b2a_hex", (r"nhị phân", r"cơ số mười sáu|thập lục phân", r"dưới dạng byte|trả về bytes")),
)


def described_section(question):
    text = _normalized(question)
    matches = [name for name, cues in _DESCRIBED_SECTIONS if all(re.search(cue, text) for cue in cues)]
    return matches[0] if len(matches) == 1 else None


def behavior_phrases(question):
    """English conditions used in prose, after a section has been identified."""
    text = _normalized(question)
    conditions = (
        (r"đích.{0,18}(?:đã có|tồn tại)", "already exists"),
        (r"(?:nhiều|thừa) (?:ô|cột|trường)", "more fields"),
        (r"(?:ít|thiếu) (?:ô|cột|trường)", "fewer fields"),
    )
    return [phrase for pattern, phrase in conditions if re.search(pattern, text)]


# Each facet is a short English search phrase scoped to its own API section.
# Use only when all the Vietnamese cues for the behavior are present.
_SECTION_FACETS = (
    ((r"\bjson\b", r"chuỗi|văn bản",
      r"unicode|non-ascii|ngoài ascii|tiếng việt|chữ có dấu|nguyên chữ",
      r"thoát|escape|giữ nguyên|viết nguyên|thay bằng mã"),
     {"json.dumps": ("json formatted str", "same meaning"),
      "json.dump": ("ensure_ascii is true", "non-ascii characters escaped", "ensure_ascii is false")}),
    ((r"đường dẫn", r"chung|giống nhau", r"ký tự|kí tự|chữ cái|tiền tố"),
     {"os.path.commonpath": ("longest common sub-path", "valid path"),
      "os.path.commonprefix": ("character-by-character", "invalid paths")}),
    ((r"đống|heap", r"(?:chèn|đẩy|thêm)[^.!?;]{0,85}(?:lấy|rút|bỏ)", r"nhỏ nhất|cực tiểu|min-heap",
      r"(?:lấy|rút|bỏ)[^.!?;]{0,85}(?:chèn|đẩy|thêm)"),
     {"heapq.heappushpop": ("push item on the heap",),
      "heapq.heapreplace": ("pop and return", "larger than the item added")}),
    ((r"\b(?:tách|chia|cắt)\b", r"chuỗi|dòng (?:văn bản|chữ)", r"khoảng trắng|dấu cách",
      r"phân cách|dấu phẩy|dấu ngăn|dấu tách|trường trống|mục rỗng|phần tử rỗng"),
     {"str.split": ("delimit empty strings", "consecutive whitespace")}),
    ((r"địa chỉ web|\burl\b", r"năm thành phần|5 thành phần|năm trường", r"tham số|chấm phẩy"),
     {"urllib.parse.urlsplit": ("does not split the params", "5-item named tuple", "url scheme specifier")}),
    ((r"ngẫu nhiên|lấy mẫu|rút bi|bốc thăm", r"không (?:hoàn|bỏ|trả) lại", r"số lượng|số lần|lặp lại"),
     {"random.sample": ("sampling without replacement", "each occurrence", "counts parameter")}),
)


def section_facets(question):
    text = _normalized(question)
    matches = [facets for cues, facets in _SECTION_FACETS if all(re.search(cue, text) for cue in cues)]
    return matches[0] if len(matches) == 1 else {}


_AFFIX_SECTIONS = (
    (r"\b(?:tiền tố|mở đầu|ở đầu(?! vào)|đầu (?:của )?chuỗi|(?:ký tự|kí tự|bytes?|phần) đầu(?! vào))\b",
     "prefix", "removeprefix", "lstrip", "starts with the prefix string", "leading"),
    (r"\b(?:hậu tố|kết thúc|đuôi|ở cuối|cuối (?:của )?chuỗi|(?:ký tự|kí tự|bytes?|phần) cuối)\b",
     "suffix", "removesuffix", "rstrip", "ends with the suffix string", "trailing"),
)


def affix_source_facets(question):
    """Find both definitions for literal and set-based removal at the same edge."""
    text = _normalized(question)
    cues = (
        r"\b(?:bỏ|gỡ|xóa|xoá|cắt|lược)\b",
        r"\b(?:còn|so sánh|so với|khác gì|khác nhau|khác thế nào|thay vì|nếu chỉ|trong khi)\b",
        r"\b(?:tiền tố|hậu tố|cụm (?:mở đầu|kết thúc)|(?:đúng|nguyên) (?:cả |một )?(?:cụm|đoạn|chuỗi))\b",
        r"\b(?:tập(?: hợp)?|nhóm) (?:các )?(?:k[ýí] tự|bytes?|giá trị byte)\b",
    )
    if not all(re.search(cue, text) for cue in cues):
        return {}
    sides = [side for side in _AFFIX_SECTIONS if re.search(side[0], text)]
    if len(sides) != 1:
        return {}
    binary = re.search(r"\b(?:bytes?|bytearray|nhị phân)\b", text)
    text_owner = r"\b(?:str|chuỗi văn bản|chuỗi unicode)\b"
    both_owners = (r"\b(?:chuỗi (?:và|hoặc|hay|so với) (?:bytes?|bytearray|dữ liệu nhị phân)|"
                   r"(?:bytes?|bytearray|dữ liệu nhị phân) (?:và|hoặc|hay|so với) chuỗi)\b")
    if binary and re.search(text_owner + "|" + both_owners, text):
        return {}
    _, edge, literal, strip, phrase, direction = sides[0]
    owner = "bytes" if binary else "str"
    lead = f"with specified {direction} bytes removed" if binary else f"with {direction} characters removed"
    return {f"{owner}.{literal}": (phrase,),
            f"{owner}.{strip}": (lead, f"the chars argument is not a {edge}")}


def answer_source_facets(question):
    text = _normalized(question)
    rules = (
        ("asyncio.wait_for", (r"\basyncio\.wait_for\b", r"hết (?:thời gian|hạn)|timeout",
                             r"ngoại lệ|exception|raises?"),
         ("raises asyncio.timeouterror", "raises timeouterror")),
        ("math.trunc", (r"(?:bỏ|cắt|loại bỏ) phần (?:lẻ|thập phân)", r"số âm|làm tròn|phần nguyên"),
         ("fractional part removed",)),
        ("statistics.pstdev", (r"quần thể|tổng thể", r"độ lệch chuẩn|căn bậc hai của phương sai"),
         ("population standard deviation",)),
        ("collections.ChainMap", (r"từ điển|ánh xạ", r"view|khung nhìn", r"lần lượt|theo thứ tự"),
         ("groups multiple dicts", "lookups search the underlying mappings")),
        ("collections.ChainMap", (r"\bcollections\.chainmap\b", r"\bđọc\b", r"\b(?:ghi|gán)\b"),
         ("groups multiple dicts", "lookups search the underlying mappings")),
        ("random.choices", (r"trọng số|weights", r"tích lũy|tích luỹ|cum_weights", r"đồng thời|cùng lúc|cả hai"),
         ("typeerror to specify both",)),
        ("itertools.accumulate", (r"\bitertools\.accumulate\b", r"\binitial\s*="),
         ("leads off with the initial value", "total = initial", "total = func(total, element)", "func=operator.add")),
        ("zip", (r"(?<![\w.])zip\b", r"\bstrict\s*=\s*true\b"),
         ("stops when the shortest iterable", "it raises a valueerror if one iterable",
          "is exhausted before the others", "returns an iterator of tuples")),
        ("collections.Counter.subtract", (r"\bcollections\.counter\b", r"\.subtract\s*\("),
         ("elements are subtracted from an iterable",)),
    )
    matches = {name: phrases for name, cues, phrases in rules if all(re.search(cue, text) for cue in cues)}
    return matches if len(matches) == 1 else {}


_TECHNICAL_TERMS = {
    "regular expression": ("biểu thức chính quy", "mẫu chính quy"),
    "match whole": ("khớp toàn bộ", "khớp cả"),
    "partial match": ("khớp một phần",),
    "no match": ("không khớp",),
    "invalid syntax": ("sai cú pháp", "cú pháp không hợp lệ"),
    "parse": ("phân tích cú pháp",),
    "deserialize": ("giải tuần tự",),
    "decoded": ("đã giải mã", "giải mã"),
    "character encoding": ("bảng mã", "mã hóa ký tự"),
    "in place": ("tại chỗ",),
    "linear time": ("thời gian tuyến tính",),
    "heap": ("cấu trúc đống", "đống nhị phân"),
    "data class": ("lớp dữ liệu",),
    "deep copy": ("sao chép sâu", "bản sao sâu"),
    "recursive": ("đệ quy",),
    "nested": ("lồng nhau",),
    "context manager": ("quản lý ngữ cảnh", "trình quản lý ngữ cảnh", "khối with", "câu lệnh with"),
    "suppress exceptions": ("bỏ qua ngoại lệ", "bỏ qua một số ngoại lệ", "bỏ qua lỗi"),
    "resume execution": ("chạy tiếp", "tiếp tục thực thi"),
    "metadata": ("siêu dữ liệu", "giữ metadata", "giữ được metadata"),
    "timestamps": ("dấu thời gian", "mốc thời gian"),
    "least recently used": ("ít dùng gần đây nhất", "dùng ít gần đây nhất", "lâu nhất không dùng"),
    "cache": ("bộ nhớ đệm",),
    "hashable": ("băm được", "có thể băm", "tính được giá trị băm"),
    "unbounded": ("không giới hạn", "không có giới hạn"),
    "arithmetic mean": ("trung bình cộng", "trung bình số học"),
    "insertion point": ("vị trí chèn", "điểm chèn"),
    "sorted list": ("danh sách đã sắp xếp", "dãy đã sắp xếp", "danh sách có thứ tự"),
    "duplicate values": ("phần tử trùng nhau", "giá trị trùng nhau", "phần tử bằng nhau"),
    "split into components": ("tách thành phần", "tách thành các phần"),
    "path parameters": ("tham số đường dẫn",),
    "validation": ("xác thực", "kiểm tra tính hợp lệ"),
    "relative tolerance": ("sai số tương đối", "dung sai tương đối"),
    "absolute tolerance": ("sai số tuyệt đối", "dung sai tuyệt đối"),
    "close": ("gần bằng nhau", "gần chính nó"),
    "random sampling": ("lấy mẫu ngẫu nhiên", "chọn mẫu ngẫu nhiên"),
    "without replacement": ("không hoàn lại", "không lặp lại"),
    "shuffle": ("xáo trộn", "trộn ngẫu nhiên"),
    "random number generator": ("hàm sinh số", "hàm tạo số ngẫu nhiên", "bộ sinh số ngẫu nhiên"),
    "asynchronous task": ("tác vụ bất đồng bộ", "công việc bất đồng bộ"),
    "timeout": ("hết thời gian", "hết hạn chờ", "thời hạn chờ"),
    "cancel task": ("hủy tác vụ", "huỷ tác vụ", "hủy công việc"),
    "symbolic link": ("liên kết tượng trưng", "liên kết mềm"),
}
_SUPPORTING_TERMS = {
    "file": ("tệp", "file"), "string": ("chuỗi",), "read": ("đọc",), "write": ("ghi",),
    "contents": ("nội dung",), "close": ("đóng",), "dictionary": ("từ điển",),
    "list": ("danh sách",), "set": ("tập hợp",), "sequence": ("dãy", "chuỗi tuần tự"),
    "empty": ("rỗng",), "exception": ("ngoại lệ",), "error": ("lỗi",), "return": ("trả về",),
    "copy": ("sao chép",), "arguments": ("đối số",), "parameter": ("tham số",),
    "optional": ("tùy chọn", "tuỳ chọn"), "preserve": ("bảo toàn", "giữ nguyên"),
    "left": ("bên trái",), "right": ("bên phải",), "split": ("tách",),
}
_LITERALS = ("JSON", "TOML", "URL", "UTF-8", "ISO 8601", "LRU", "NaN", "inf", "-inf", "metadata",
             "None", "bytes", "bytearray", "str", "tuple", "maxsize", "key")

_PHRASES = {
    phrase: (term, True) for term, phrases in _TECHNICAL_TERMS.items() for phrase in phrases
}
_PHRASES.update({phrase: (term, False) for term, phrases in _SUPPORTING_TERMS.items() for phrase in phrases})
_PHRASES.update({term.casefold(): (term, False) for term in _LITERALS})

# A single term can describe many APIs. Use a combination of cues to select
# candidates, and leave semantic retrieval available for other interpretations.
_API_CUES = (
    ("re.fullmatch", {"regular expression", "match whole"}),
    ("re.search", {"regular expression", "find", "first match"}),
    ("re.search", {"regular expression", "search anywhere"}),
    ("json.loads", {"JSON", "string", "deserialize"}),
    ("tomllib.loads", {"TOML", "string", "parse"}),
    ("dataclasses.asdict", {"data class", "dictionary", "deep copy"}),
    ("shutil.copy2", {"copy", "file", "metadata"}),
    ("functools.lru_cache", {"cache", "least recently used"}),
    ("bisect.bisect_left", {"insertion point", "sorted list", "left"}),
    ("bisect.bisect_right", {"insertion point", "sorted list", "right"}),
    ("math.isclose", {"close", "relative tolerance", "absolute tolerance"}),
    ("random.sample", {"random sampling", "without replacement"}),
    ("random.choices", {"random sampling", "with replacement"}),
    ("random.shuffle", {"shuffle", "list", "in place"}),
    ("heapq.heapify", {"heap", "in place", "linear time"}),
    ("contextlib.suppress", {"context manager", "suppress exceptions"}),
    ("asyncio.wait_for", {"asynchronous task", "cancel task", "timeout"}),
    ("statistics.mean", {"arithmetic mean", "sequence"}),
    ("urllib.parse.urlparse", {"URL", "split", "split path parameters"}),
    ("urllib.parse.urlparse", {"URL", "split into components", "split path parameters"}),
    ("urllib.parse.urlsplit", {"URL", "split", "keep path parameters"}),
    ("urllib.parse.urlsplit", {"URL", "split into components", "keep path parameters"}),
    ("pathlib.Path.is_symlink", {"path", "symbolic link", "check"}),
    ("os.path.islink", {"path", "symbolic link", "check"}),
)
_ADDITIONAL_CUES = {
    "tìm": ("find", False),
    "phần đầu tiên": ("first match", False),
    "kết quả khớp đầu tiên": ("first match", False),
    "vị trí khớp đầu tiên": ("first match", False),
    "đường dẫn": ("path", False),
    "kiểm tra": ("check", False),
    "khớp ở vị trí bất kỳ": ("search anywhere", True),
    "khớp một đoạn bất kỳ": ("search anywhere", True),
    "tìm ở bất kỳ vị trí nào": ("search anywhere", True),
    "không cần khớp toàn bộ": ("whole match not required", True),
    "không muốn khớp toàn bộ": ("whole match not required", True),
    "không bắt buộc khớp toàn bộ": ("whole match not required", True),
    "có hoàn lại": ("with replacement", True),
    "cho phép lặp lại": ("with replacement", True),
    "kể cả tham số đường dẫn": ("split path parameters", True),
    "bao gồm tham số đường dẫn": ("split path parameters", True),
    "tách riêng tham số đường dẫn": ("split path parameters", True),
    "tách tham số đường dẫn": ("split path parameters", True),
    "không tách riêng tham số đường dẫn": ("keep path parameters", True),
    "không tách tham số đường dẫn": ("keep path parameters", True),
    "không cần tách tham số đường dẫn": ("keep path parameters", True),
    "không muốn tách tham số đường dẫn": ("keep path parameters", True),
    "giữ nguyên tham số đường dẫn": ("keep path parameters", True),
}
_GUIDED_PHRASES = {**_PHRASES, **_ADDITIONAL_CUES}
_HINT_ONLY_TERMS = {term for term, technical in _ADDITIONAL_CUES.values() if not technical}

# General concepts for English keyword search in the documentation.
_KEYWORD_TERMS = {
    "absolute path": ("đường dẫn tuyệt đối",), "relative path": ("đường dẫn tương đối",),
    "directory": ("thư mục",), "temporary directory": ("thư mục tạm",),
    "directory tree": ("cây thư mục",), "file extension": ("phần mở rộng", "đuôi tệp", "đuôi file"),
    "file descriptor": ("mô tả tệp", "bộ mô tả tệp"), "file object": ("đối tượng tệp", "đối tượng file"),
    "binary file": ("tệp nhị phân", "file nhị phân"), "archive": ("tệp lưu trữ", "kho lưu trữ"),
    "compression": ("nén", "nén dữ liệu"), "decompress": ("giải nén",),
    "file permissions": ("quyền truy cập tệp", "quyền tệp"), "working directory": ("thư mục làm việc",),
    "buffer": ("bộ đệm", "vùng đệm"), "checksum": ("mã kiểm tra", "tổng kiểm tra"),
    "hash digest": ("mã băm", "giá trị băm"), "file header": ("đầu tệp", "phần đầu tệp", "tiêu đề tệp"),
    "character": ("ký tự", "kí tự"), "whitespace": ("khoảng trắng", "dấu cách"),
    "indentation": ("thụt lề", "thụt đầu dòng", "độ thụt"), "newline": ("xuống dòng", "dòng mới"),
    "delimiter": ("dấu phân cách", "ký tự phân cách", "dấu ngăn cách"), "separator": ("ký tự ngăn cách",),
    "prefix": ("tiền tố",), "suffix": ("hậu tố",), "case insensitive": ("không phân biệt hoa thường", "không phân biệt chữ hoa chữ thường"),
    "lowercase": ("chữ thường", "ký tự thường"), "uppercase": ("chữ hoa", "chữ in hoa"),
    "normalization": ("chuẩn hóa", "chuẩn hoá"), "escape characters": ("thoát ký tự", "mã thoát", "ký tự thoát"),
    "binary": ("nhị phân",), "hexadecimal": ("thập lục phân", "hệ 16", "hệ mười sáu", "cơ số 16"),
    "byte": ("byte",), "digit": ("chữ số",), "floating point": ("dấu phẩy động", "dấu chấm động", "số thực"),
    "integer": ("số nguyên",), "decimal place": ("chữ số thập phân", "chữ số sau dấu phẩy"),
    "rounding": ("làm tròn",), "towards zero": ("về phía 0", "về phía số không"),
    "square root": ("căn bậc hai",), "remainder": ("số dư", "phần dư"),
    "numerator": ("tử số",), "denominator": ("mẫu số",), "fraction": ("phân số",),
    "standard deviation": ("độ lệch chuẩn",), "variance": ("phương sai",), "median": ("trung vị",),
    "weighted average": ("trung bình có trọng số", "trung bình trọng số"),
    "iterator": ("trình lặp", "bộ lặp", "đối tượng lặp"), "iterable": ("đối tượng có thể lặp", "đối tượng khả lặp"),
    "generator": ("hàm sinh", "trình sinh", "bộ sinh"), "slice": ("lát cắt", "cắt lát"),
    "index": ("chỉ mục", "chỉ số", "vị trí"), "mapping": ("ánh xạ",),
    "queue": ("hàng đợi",), "stack": ("ngăn xếp",), "double ended queue": ("hàng đợi hai đầu",),
    "sorted": ("đã sắp xếp", "có thứ tự"), "consecutive": ("liên tiếp", "liền nhau"),
    "keyword argument": ("đối số theo tên", "đối số từ khóa", "đối số từ khoá", "đối số có tên"),
    "positional argument": ("đối số vị trí", "đối số theo vị trí"), "default value": ("giá trị mặc định",),
    "placeholder": ("giữ chỗ", "chỗ giữ chỗ"), "template": ("mẫu chuỗi", "mẫu văn bản"),
    "time zone": ("múi giờ",), "duration": ("khoảng thời gian", "thời lượng"),
    "unix timestamp": ("mốc thời gian unix", "dấu thời gian unix"), "calendar": ("lịch",),
    "network address": ("địa chỉ mạng",), "query string": ("chuỗi truy vấn",), "web address": ("địa chỉ web",),
}
_KEYWORD_SUPPORT = {
    "file": ("tập tin",), "path": ("đường dẫn",), "element": ("phần tử",), "value": ("giá trị",),
    "key": ("khóa", "khoá"), "function": ("hàm",), "method": ("phương thức",), "object": ("đối tượng",),
    "create": ("tạo",), "remove": ("xóa", "xoá", "gỡ", "bỏ"), "insert": ("chèn",),
    "append": ("nối thêm", "nối sau"), "split": ("chia",), "group": ("nhóm", "gom"),
    "missing": ("thiếu", "vắng", "chưa có"), "empty": ("trống",), "existing": ("đã tồn tại", "đã có"),
    "count": ("đếm", "số lần"), "sum": ("cộng", "tổng"), "error": ("báo lỗi",),
    "argument": ("tham biến",), "option": ("cờ",),
}
_KEYWORD_LITERALS = ("ASCII", "Unicode", "CSV", "ZIP", "CRC", "GZIP", "Base64", "UTF-8", "UTF-16",
                     "UTF-32", "ISO 8601", "UTC", "IPv4", "IPv6", "HTTP", "HTTPS", "SHA-256")
_KEYWORD_PHRASES = {**_GUIDED_PHRASES,
                    **{phrase: (term, False) for term, phrases in _KEYWORD_SUPPORT.items() for phrase in phrases},
                    **{phrase: (term, True) for term, phrases in _KEYWORD_TERMS.items() for phrase in phrases},
                    **{term.casefold(): (term, True) for term in _KEYWORD_LITERALS}}


def _phrase_pattern(phrases):
    alternatives = "|".join(re.escape(p) for p in sorted(phrases, key=len, reverse=True))
    return re.compile(r"(?<!\w)(?:" + alternatives + r")(?!\w)")


_PATTERN = _phrase_pattern(_PHRASES)
_GUIDED_PATTERN = _phrase_pattern(_GUIDED_PHRASES)
_KEYWORD_PATTERN = _phrase_pattern(_KEYWORD_PHRASES)


def _fold_vietnamese(text):
    decomposed = unicodedata.normalize("NFD", text.casefold().replace("đ", "d"))
    return " ".join("".join(c for c in decomposed if not unicodedata.combining(c)).split())


# General concepts, not a mapping from questions to API symbols.
_CONCEPTS = {
    "giai thừa": "factorial", "ước chung lớn nhất": "greatest common divisor",
    "bội chung nhỏ nhất": "least common multiple", "số hữu hạn": "finite",
    "vô cực": "infinity", "số thập phân": "decimal", "số mũ": "exponent",
    "hệ số": "coefficient", "độ chính xác": "precision", "âm": "negative",
    "dung lượng ổ đĩa": "disk usage", "còn trống": "free", "đã dùng": "used",
    "thư mục hiện tại": "current directory", "tệp tạm": "temporary files",
    "đồng hồ": "clock", "giây": "seconds", "chạy lùi": "go backwards",
    "thập lục phân": "hexadecimal", "ngẫu nhiên": "random", "dãy": "sequence",
    "lớn nhất": "largest", "nhỏ nhất": "smallest", "cách đều": "evenly spaced",
    "ký tự đặc biệt": "special characters", "nguyên văn": "literal",
    "khớp": "match", "mẫu": "pattern", "tên tệp": "filename",
    "phân biệt chữ hoa thường": "case sensitive", "ký tự đại diện": "wildcard",
    "dấu chấm": "period", "phần gốc": "root", "bảng chữ cái": "alphabet",
    "giải mã": "decode", "chuỗi ngẫu nhiên": "random text string",
    "đối tượng python": "python object", "nén dữ liệu": "compress",
}


_CONCEPT_PHRASES = {**_KEYWORD_PHRASES, **{k: (v, True) for k, v in _CONCEPTS.items()}}
_CONCEPT_PATTERN = _phrase_pattern(_CONCEPT_PHRASES)


def _folded_phrases():
    # Ambiguous unaccented spellings must not silently select the last meaning.
    meanings = {}
    for phrase, value in _CONCEPT_PHRASES.items():
        if phrase in {"cờ", "trống", "đóng", "âm"}:
            continue  # co/trong/dong/am also occur as unrelated common words
        meanings.setdefault(_fold_vietnamese(phrase), set()).add(value)
    return {k: next(iter(v)) for k, v in meanings.items() if len(v) == 1}


_FOLDED = _folded_phrases()
_FOLDED_PATTERN = _phrase_pattern(_FOLDED)


def vietnamese_concepts(question):
    text = _normalized(question)
    if text.isascii():
        if not re.search(r"\b(?:ham|nao|muon|lam|gi|tim|dung|trong|kiem tra)\b", text):
            return ()
        matches = _matched_terms(text, _FOLDED_PATTERN, _FOLDED)
    else:
        matches = _matched_terms(text, _CONCEPT_PATTERN, _CONCEPT_PHRASES)
    if len(matches) < 2 or not any(matches.values()):
        return ()
    return tuple(sorted(matches, key=lambda term: not matches[term])[:10])


def _normalized(question):
    return " ".join(unicodedata.normalize("NFC", question).casefold().split())


def _matched_terms(question, pattern, phrases):
    matches = {}
    for match in pattern.finditer(question):
        term, technical = phrases[match[0]]
        matches[term] = matches.get(term, False) or technical
    return matches


def english_query_terms(question):
    """Return one short supplemental query when a technical phrase and context are present."""
    return expand_vietnamese_query(question)[0]


def expand_vietnamese_query(question, *, api_hints=False):
    """Return supplemental English terms and optional documentation section candidates."""
    pattern, phrases = (_GUIDED_PATTERN, _GUIDED_PHRASES) if api_hints else (_PATTERN, _PHRASES)
    matches = _matched_terms(_normalized(question), pattern, phrases)
    hints = tuple(dict.fromkeys(api for api, cues in _API_CUES if cues <= matches.keys())) if api_hints else ()
    selected = [(term, technical) for term, technical in matches.items()
                if hints or term not in _HINT_ONLY_TERMS][:10]
    if len(selected) < 2 or not any(technical for _, technical in selected):
        return None, ()
    return " ".join(term for term, _ in selected), hints


def english_keyword_terms(question):
    """Extract distinct English phrases for lexical ranking of Vietnamese questions."""
    normalized = _normalized(question)
    if not any(char.isalpha() and not char.isascii() for char in normalized):
        return ()
    matches = _matched_terms(normalized, _KEYWORD_PATTERN, _KEYWORD_PHRASES)
    if len(matches) < 2 or not any(matches.values()):
        return ()
    return tuple(sorted(matches, key=lambda term: not matches[term])[:10])
