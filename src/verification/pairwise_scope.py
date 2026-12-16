"""Concrete outputs for direct pairwise questions with integer-list inputs."""
import re

from .evidence import contiguous_passages
from ..core.version_policy import eligible


_INTEGER_LIST = r"\[\s*(?:-?\d{1,12}(?:\s*,\s*-?\d{1,12}){0,15}\s*,?\s*)?\]"
_DIRECT_QUESTION = re.compile(
    rf"(?:"
    rf"(?:cho ra gì nếu đầu vào là|trả về gì với)\s*(?P<described>{_INTEGER_LIST})"
    rf"|(?<![\w.])itertools\.pairwise\(\s*(?P<call>{_INTEGER_LIST})\s*\)\s*(?:trả về gì|cho ra gì)"
    rf")\s*\?"
)
_SHORT_FOLLOW_UP = re.compile(
    rf"\s*nếu (?:đầu vào (?:là|chỉ có)|chỉ có)\s*(?P<input>{_INTEGER_LIST})\s+thì\s+"
    r"(?:bộ lặp (?:còn|có) phần tử nào|(?:còn|có) (?:cặp|phần tử) nào|trả về gì|cho ra gì)\s*\?"
)
_EMPTY_RULE = "it will be empty if the input iterable has fewer than two values"


def pairwise_examples(question, versions, evidence):
    text = question.casefold()
    if "itertools.pairwise" not in text or not versions:
        return []
    # Require a direct question about the supplied input. A filter, slice or
    # transformation after the list can change the expected result.
    inputs = []
    for match in _DIRECT_QUESTION.finditer(text):
        values = [int(token) for token in re.findall(r"-?\d+", match["call"] or match["described"])]
        prefix = re.split(r"[!?]|\.\s", text[:match.start()])[-1]
        explicit_api = match["call"] is not None or "itertools.pairwise" in prefix
        if explicit_api or len(values) >= 2:
            inputs.append(values)
        if explicit_api and (follow_up := _SHORT_FOLLOW_UP.match(text, match.end())):
            short_input = [int(token) for token in re.findall(r"-?\d+", follow_up["input"])]
            if len(short_input) < 2:
                inputs.append(short_input)
    if not inputs:
        return []

    docs = [item for item in evidence if item["evidence_role"] == "ordinary"
            and item["url"].endswith("#itertools.pairwise")]
    passage_sets = [
        [" ".join(body.casefold().split()) for body in contiguous_passages(
            item for item in docs if eligible(item, version)
        )]
        for version in versions
    ]
    rules = {short: all(any(phrase in body for body in passages) for passages in passage_sets)
             for short, phrase in ((False, "successive overlapping pairs"), (True, _EMPTY_RULE))}
    return [{"input": values, "python_output": repr(list(zip(values, values[1:])))}
            for values in inputs if rules[len(values) < 2]]


def _mentions_short_case(text, values):
    literal = r"\[\s*" + (re.escape(str(values[0])) + r"\s*,?\s*" if values else "") + r"\]"
    # If the draft addresses the input in prose, let semantic verification
    # judge the conclusion. This check only catches an omitted case.
    return re.search(
        literal + r"|\brỗng\b|\b(?:ít hơn|dưới|chưa đủ) (?:hai|2)\b"
        r"|\b(?:một|1) (?:phần tử|giá trị|đầu vào)\b"
        r"|\b(?:không|chẳng) (?:có|còn|tạo|phát|sinh|trả|cho|chứa)\b"
        r"|\b(?:0|không) (?:cặp|phần tử)\b|(?:^|[.!?]\s+)không[.!]?(?:\s|$)",
        text,
    )


def pairwise_coverage(question, versions, claims, evidence):
    for example in pairwise_examples(question, versions, evidence):
        values = example["input"]
        for version in versions:
            text = " ".join(c["text"] for c in claims if version in c["applies_to"]).casefold()
            if len(values) < 2:
                if not _mentions_short_case(text, values):
                    return {"complete": False, "reason": f"Thiếu kết quả cho đầu vào {values} ở Python {version}."}
                continue
            # Check an explicitly enumerated answer only when this list is
            # the sole multi-element input, so another case cannot interfere.
            if len(re.findall(r"\[\s*-?\d+\s*,", question)) == 1:
                pair = r"\(\s*-?\d{1,12}\s*,\s*-?\d{1,12}\s*\)"
                for output in re.finditer(r"(?:^|[.!]\s+)(?:các|hai) cặp (?:thu được )?lần lượt là\s*(" + pair +
                                          r"(?:\s*(?:,|và)\s*" + pair + r")*)\s*[.!]", text):
                    numbers = [int(n) for n in re.findall(r"-?\d+", output[1])]
                    if list(zip(numbers[::2], numbers[1::2])) != list(zip(values, values[1:])):
                        return {"complete": False, "reason": f"Dãy cặp nêu cho {values} ở Python {version} sai."}
            # An echoed input list does not supply any output values. Defer
            # prose number words and references by position to semantic review.
            literal = r"\[\s*" + r"\s*,\s*".join(map(str, example["input"])) + r"\s*\]"
            remaining = re.sub(r"(?:đầu vào(?: là)?\s*|pairwise\(\s*)" + literal, "", text)
            remaining = re.sub(r"(?:ít|nhỏ) hơn hai (?:giá trị|phần tử)", "", remaining)
            remaining = remaining.replace("ít hơn một so với", "")
            if re.search(r"\b(?:không|một|hai|ba|bốn|năm|sáu|bảy|tám|chín|mười|đầu tiên|thứ)\b", remaining):
                continue
            if any(not re.search(r"(?<!\d)" + str(abs(n)) + r"(?!\d)", remaining)
                   for n in example["input"]):
                return {"complete": False, "reason": f"Thiếu giá trị của các cặp cho {example['input']} ở Python {version}."}
