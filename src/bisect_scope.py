"""Verify bisection claims against documented position and partition rules."""
import bisect
import re
from urllib.parse import urlsplit

from .evidence import contiguous_passages


_INTEGER = r"[+-]?[0-9]{1,18}"
_ARRAY = rf"\[\s*(?P<array>{_INTEGER}(?:\s*,\s*{_INTEGER})*)\s*\]"
_EQUAL_VALUES = rf"(?:giá trị|(?:các )?phần tử) bằng (?P<value>{_INTEGER})"
_QUESTION = re.compile(
    rf"(?:python 3\.\d+(?: và 3\.\d+)?: )?gọi (?:bisect\.)?bisect_(?P<api>left|right)"
    rf"\({_ARRAY},\s*(?P<key>{_INTEGER})\)"
    rf" thì (?:{_EQUAL_VALUES} nằm ở phía nào của điểm chèn|"
    rf"điểm chèn nằm trước hay sau (?:các )?phần tử bằng (?P<point_value>{_INTEGER}))\?"
)
_VALUE_CLAIM = re.compile(
    rf"{_EQUAL_VALUES} nằm (?:ở )?bên (?P<side>trái|phải) (?:của|so với) điểm chèn"
    r"(?:, tính cả phần tử (?P<boundary>ngay tại|ngay trước) điểm chèn)?\.?"
)
_POINT_CLAIM = re.compile(
    rf"điểm chèn nằm (?P<side>trước|sau|bên trái(?: của)?|bên phải(?: của)?) {_EQUAL_VALUES}\.?"
)
_SOURCE = {
    "left": re.compile(r"the insertion point will be before \(to the left of\) any existing entries"),
    "right": re.compile(r"an insertion point which comes after \(to the right of\) any existing entries of x"),
}
_BOUNDED_INDEX_QUESTION = re.compile(
    rf"(?:python 3\.\d+(?: và 3\.\d+)?: )?trong (?:danh sách|dãy) {_ARRAY}, "
    rf"chỉ tìm từ (?:đầu dãy|(?:vị trí|chỉ số) (?P<lo>{_INTEGER})) đến trước (?:vị trí|chỉ số) (?P<hi>{_INTEGER})\. "
    rf"nếu dùng (?:bisect\.)?bisect_(?P<api>left|right) tìm chỗ chèn (?P<key>{_INTEGER}) "
    r"thì chỉ số trả về là bao nhiêu\?"
)
_BOUNDED_INDEX_CLAIM = re.compile(
    rf"(?:chỉ số|vị trí) trả về là (?P<index>{_INTEGER})(?:, ngay sau "
    rf"(?:(?P<count>một|hai|ba|{_INTEGER}) số (?P<value>{_INTEGER}) thuộc đoạn tìm kiếm|"
    rf"(?P<all>toàn bộ) các số (?P<whole_value>{_INTEGER}) của danh sách))?\.?"
)
_INDEX_FRAME_QUESTION = re.compile(
    rf"(?:python 3\.\d+(?: và 3\.\d+)?: )?với (?:dãy|danh sách) {_ARRAY}, "
    rf"tìm chỗ chèn (?P<key>{_INTEGER}) bằng (?:bisect\.)?bisect_(?P<api>left|right)"
    rf" khi bắt đầu từ chỉ số (?P<lo>{_INTEGER}) và dừng trước chỉ số (?P<hi>{_INTEGER})\. "
    r"chỉ số trả về theo dãy ban đầu hay theo đoạn đang xét\?"
)
_INDEX_FRAME_CLAIM = re.compile(
    rf"(?:bisect\.)?bisect_(?P<api>left|right) trả chỉ số (?P<index>{_INTEGER})"
    r" theo (?P<frame>dãy ban đầu|đoạn đang xét)\.?"
)
_UPPER_BOUND_QUESTION = re.compile(
    rf"(?:python 3\.\d+(?: và 3\.\d+)?: )?(?:dãy|danh sách) là {_ARRAY}\. "
    rf"dùng (?:bisect\.)?bisect_(?P<api>left|right) để tìm chỗ chèn {_INTEGER}"
    rf" với lo bằng (?P<lo>{_INTEGER}) và hi bằng (?P<hi>{_INTEGER})\. "
    rf"phần tử tại (?:vị trí|chỉ số) (?P<position>{_INTEGER}) có được đem ra so sánh không\?"
)
_UPPER_BOUND_CLAIM = re.compile(
    rf"phần tử ở (?:chỉ số|vị trí) (?P<position>{_INTEGER}) "
    r"(?:(?P<excluded>không nằm trong phần tìm kiếm) vì hi là cận trên loại trừ|"
    r"vẫn nằm trong phần tìm kiếm vì hi được tính cả)\.?"
)
_PARTITION_SOURCE = {
    "left": re.compile(r"all\(val < x for val in a\[lo : i\]\) for the left side and "
                       r"all\(val >= x for val in a\[i : hi\]\) for the right side"),
    "right": re.compile(r"all\(val <= x for val in a\[lo : i\]\) for the left side and "
                        r"all\(val > x for val in a\[i : hi\]\) for the right side"),
}
_COUNT = {"một": "1", "hai": "2", "ba": "3"}
_KEY_ARGUMENT_QUESTION = re.compile(
    r"(?:python 3\.\d+(?: và 3\.\d+)?: )?muốn dùng (?:bisect\.)?bisect_(?P<api>left|right)"
    r" để tìm chỗ chèn theo độ dài trong danh sách chuỗi, với key là len\. "
    rf"nếu đã biết độ dài cần tìm là (?P<length>{_INTEGER}), đối số x nên là số (?P<number>{_INTEGER})"
    rf" hay một chuỗi dài (?P<chars>một|hai|ba|{_INTEGER}) ký tự\?"
)
_LENGTH_KEY_CLAIM = re.compile(
    rf"truyền x là số(?: nguyên)? (?P<length>{_INTEGER}) vì (?:bisect\.)?bisect_(?P<api>left|right)"
    r" so sánh trực tiếp x với khóa độ dài của từng chuỗi được xét\.?"
)
_STRING_KEY_CLAIM = re.compile(
    rf"truyền x là chuỗi dài (?P<chars>một|hai|ba|{_INTEGER}) ký tự vì (?:bisect\.)?bisect_(?P<api>left|right)"
    r" gọi len trên x trước khi so sánh\.?"
)
_KEY_SOURCE = re.compile(
    r"extract a comparison key from each element in the array\. "
    r"to support searching complex records, the key function is not applied to the x value"
)


def _proof_ids(api, versions, claim, evidence, source_pattern):
    if set(claim["applies_to"]) != set(versions):
        return []
    proof = []
    for version in versions:
        cited = [item for item in evidence if item["chunk_id"] in claim["evidence_ids"]
                 and item["evidence_role"] == "ordinary" and item["source_version"] == version
                 and urlsplit(item["url"]).fragment == f"bisect.bisect_{api}"]
        if not any(source_pattern.search(" ".join(body.casefold().split())) for body in contiguous_passages(cited)):
            return []
        proof.extend(item["chunk_id"] for item in cited)
    return proof


def _position_result(claim, proof, correct, reason, coverage_reason):
    verdict = {"claim_id": claim["claim_id"], "label": "supported" if correct else "contradicted",
               "evidence_ids": proof, "rule_override": True, "reason": reason}
    coverage = {"complete": True, "rule_override": True, "reason": coverage_reason}
    return [verdict], coverage


def _bounded_index_check(request, text, versions, claim, evidence, *, asks_index_frame=False):
    grammar = _INDEX_FRAME_CLAIM if asks_index_frame else _BOUNDED_INDEX_CLAIM
    assertion = grammar.fullmatch(text)
    if not assertion:
        return None
    array = [int(item) for item in request["array"].split(",")]
    lo, hi, key = int(request["lo"] or 0), int(request["hi"]), int(request["key"])
    if not 0 <= lo <= hi <= len(array):
        return None
    window = array[lo:hi]
    if window != sorted(window):
        return None
    api = request["api"]
    if asks_index_frame and api != assertion["api"]:
        return None
    proof = _proof_ids(api, versions, claim, evidence, _PARTITION_SOURCE[api])
    if not proof:
        return None
    find_index = bisect.bisect_left if api == "left" else bisect.bisect_right
    index = find_index(array, key, lo, hi)
    correct = int(assertion["index"]) == index
    if asks_index_frame:
        correct = correct and assertion["frame"] == "dãy ban đầu"
    elif correct:
        if assertion["count"]:
            count = int(_COUNT.get(assertion["count"], assertion["count"]))
            if not (api == "right" and int(assertion["value"]) == key and window.count(key) == count > 0):
                return None
        if assertion["all"]:
            if not (api == "right" and int(assertion["whole_value"]) == key
                    and array.count(key) == window.count(key) > 0):
                return None
    return _position_result(
        claim, proof, correct,
        f"Phân hoạch theo bisect_{api} dùng a[{lo}:{hi}], loại trừ hi={hi}. "
        f"Với khóa {key}, điểm chèn tính theo dãy gốc là {index}.",
        "Nhận định trả lời chỉ số chèn được hỏi.",
    )


def _upper_bound_check(request, text, versions, claim, evidence):
    assertion = _UPPER_BOUND_CLAIM.fullmatch(text)
    if not assertion:
        return None
    array = [int(item) for item in request["array"].split(",")]
    lo, hi = int(request["lo"]), int(request["hi"])
    if not 0 <= lo <= hi < len(array) or hi != int(request["position"]) or hi != int(assertion["position"]):
        return None
    if array[lo:hi] != sorted(array[lo:hi]):
        return None
    api = request["api"]
    proof = _proof_ids(api, versions, claim, evidence, _PARTITION_SOURCE[api])
    if not proof:
        return None
    return _position_result(
        claim, proof, bool(assertion["excluded"]),
        f"Hai phần a[lo:i] và a[i:hi] nằm trong a[{lo}:{hi}]. "
        f"Chỉ số hi={hi} là cận trên loại trừ, nên phần tử tại chỉ số {hi} nằm ngoài vùng so sánh.",
        "Nhận định trả lời phạm vi so sánh tại cận hi.",
    )


def _length_key_check(request, text, versions, claim, evidence):
    length = int(request["length"])
    chars = int(_COUNT.get(request["chars"], request["chars"]))
    if length < 0 or length != int(request["number"]) or length != chars:
        return None
    number_claim = _LENGTH_KEY_CLAIM.fullmatch(text)
    string_claim = _STRING_KEY_CLAIM.fullmatch(text)
    assertion = number_claim or string_claim
    api = request["api"]
    if not assertion or api != assertion["api"]:
        return None
    proof = _proof_ids(api, versions, claim, evidence, _KEY_SOURCE)
    if not proof:
        return None
    correct = bool(number_claim and int(number_claim["length"]) == length)
    return _position_result(
        claim, proof, correct,
        f"bisect_{api} so sánh x với khóa độ dài do len trả về cho các chuỗi được xét. "
        f"Hàm giữ nguyên x khi so sánh, nên cần truyền số nguyên {length}.",
        "Nhận định trả lời giá trị cần truyền cho x.",
    )


def bisect_position_check(question, versions, claims, evidence):
    """Handle a single position or argument question with documented inputs."""
    if len(claims) != 1:
        return None
    question = " ".join(question.casefold().split())
    claim = claims[0]
    text = " ".join(claim["text"].casefold().split())
    bounded = _BOUNDED_INDEX_QUESTION.fullmatch(question)
    if bounded:
        return _bounded_index_check(bounded, text, versions, claim, evidence)
    index_frame = _INDEX_FRAME_QUESTION.fullmatch(question)
    if index_frame:
        return _bounded_index_check(index_frame, text, versions, claim, evidence, asks_index_frame=True)
    upper_bound = _UPPER_BOUND_QUESTION.fullmatch(question)
    if upper_bound:
        return _upper_bound_check(upper_bound, text, versions, claim, evidence)
    length_key = _KEY_ARGUMENT_QUESTION.fullmatch(question)
    if length_key:
        return _length_key_check(length_key, text, versions, claim, evidence)
    request = _QUESTION.fullmatch(question)
    if not request:
        return None
    api, array_text, key, value, point_value = request.groups()
    array = [int(item) for item in array_text.split(",")]
    if int(key) != int(value or point_value) or int(key) not in array or array != sorted(array):
        return None

    values = _VALUE_CLAIM.fullmatch(text)
    point = _POINT_CLAIM.fullmatch(text)
    position = values or point
    if not position or int(position["value"]) != int(key):
        return None
    claimed_point_left = position["side"] in ("trước", "bên trái", "bên trái của")
    if values:
        boundary = values["boundary"]
        if boundary and (boundary == "ngay tại") != (values["side"] == "phải"):
            return None
        claimed_point_left = values["side"] == "phải"

    anchor = f"bisect.bisect_{api}"
    proof = _proof_ids(api, versions, claim, evidence, _SOURCE[api])
    if not proof:
        return None

    point_left = api == "left"
    before_after = "trước" if point_left else "sau"
    value_side = "phải" if point_left else "trái"
    return _position_result(
        claim, proof, claimed_point_left == point_left,
        f"Nguồn của {anchor} đặt điểm chèn {before_after} các phần tử bằng khóa. "
        f"Do đó các phần tử bằng khóa nằm bên {value_side} của điểm chèn.",
        "Nhận định trả lời quan hệ vị trí duy nhất được hỏi.",
    )
