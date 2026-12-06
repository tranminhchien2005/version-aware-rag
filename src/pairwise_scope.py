"""Concrete outputs for direct pairwise questions with integer-list inputs."""
import re

from .version_policy import eligible


def pairwise_examples(question, versions, evidence):
    text = question.casefold()
    if "itertools.pairwise" not in text:
        return []
    # Require a direct question about the supplied input. A filter, slice or
    # transformation after the list can change the expected result.
    pattern = (r"(?:cho ra gì nếu đầu vào là\s*|trả về gì với\s*|"
               r"itertools\.pairwise\(\s*)(\[\s*-?\d{1,12}(?:\s*,\s*-?\d{1,12}){1,15}\s*\])"
               r"\s*(?:\)\s*(?:trả về gì|cho ra gì))?\s*\?")
    examples = []
    for match in re.finditer(pattern, text):
        values = [int(token) for token in re.findall(r"-?\d+", match[1])]
        examples.append({"input": values, "python_output": repr(list(zip(values, values[1:])))})
    if not examples:
        return []
    for version in versions:
        if not any(eligible(e, version) and e["url"].endswith("#itertools.pairwise")
                   and "successive overlapping pairs" in " ".join(e["text"].lower().split())
                   for e in evidence):
            return []
    return examples


def pairwise_coverage(question, versions, claims, evidence):
    for example in pairwise_examples(question, versions, evidence):
        for version in versions:
            text = " ".join(c["text"] for c in claims if version in c["applies_to"]).casefold()
            # Check an explicitly enumerated answer only when this list is
            # the sole multi-element input, so another case cannot interfere.
            if len(re.findall(r"\[\s*-?\d+\s*,", question)) == 1:
                pair = r"\(\s*-?\d{1,12}\s*,\s*-?\d{1,12}\s*\)"
                for output in re.finditer(r"(?:^|[.!]\s+)(?:các|hai) cặp (?:thu được )?lần lượt là\s*(" + pair +
                                          r"(?:\s*(?:,|và)\s*" + pair + r")*)\s*[.!]", text):
                    numbers = [int(n) for n in re.findall(r"-?\d+", output[1])]
                    values = example["input"]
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
