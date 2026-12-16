"""Evaluate small literal examples only when the retrieved definition supplies the rule."""
import ast
import base64
import binascii
from itertools import accumulate
import math
import operator
import re

from ..verification.evidence import chunk_body, contiguous_passages
from ..core.version_policy import eligible


def _trunc(question):
    number = r"[+-]?\d{1,6}\.\d{1,6}"
    matches = re.findall(r"\bmath\.trunc\(\s*(" + number + r")\s*\)", question, re.I)
    matches += re.findall(r"(?:bỏ|cắt) phần lẻ của số\s+(" + number + r")(?=\s+bằng\b)", question, re.I)
    if len(matches) == 1:
        n = matches[0]
        return {f"math.trunc({n})": math.trunc(float(n))}


def _decode(question):
    literals = re.findall(r"""\bb(["'])([A-Za-z0-9+/=!$?@#% -]{1,64})\1""", question)
    if (len(literals) != 1 or "b64decode" not in question or "validate" not in question
            or "mặc định" not in question.casefold() or "altchars" in question):
        return
    data = literals[0][1].encode("ascii")
    # Limit the example to canonical standard Base64 with one extra character.
    # Padding edge cases can have different strict-mode semantics across versions.
    clean = re.sub(rb"[^A-Za-z0-9+/=]", b"", data)
    if not clean or len(clean) + 1 != len(data):
        return
    try:
        decoded = base64.b64decode(clean, validate=True)
    except binascii.Error:
        return
    if base64.b64encode(decoded) == clean:
        return {f"b64decode({data!r}, validate=False)": repr(decoded),
                f"b64decode({data!r}, validate=True)": "binascii.Error"}


def trunc_literal_verdict(claim, evidence_by_id):
    """Resolve only a standalone literal equality using the claim's own sources."""
    match = re.fullmatch(r"(?:Áp dụng\s+)?(math\.trunc\([+-]?\d{1,6}\.\d{1,6}\))"
                         r"\s*(?:cho kết quả|trả về|==|=)\s*(-?\d{1,7})[.]?", claim["text"].strip())
    if not match:
        return
    cited = [evidence_by_id[eid] for eid in claim["evidence_ids"]]
    confirmed = worked_examples(match[1], claim["applies_to"], cited).get("math.trunc")
    if confirmed:
        result = confirmed[match[1]]
        return {"label": "supported" if int(match[2]) == result else "contradicted",
                "evidence_ids": list(claim["evidence_ids"]),
                "reason": f"Theo quy tắc làm tròn về 0, {match[1]} cho kết quả {result}."}


def _chainmap(question):
    maps = re.findall(r"\b([A-Za-z_]\w*)\s*=\s*(\{[^{}]{0,150}\})", question)
    action = re.search(r"\b(?i:đọc)\s+([A-Za-z_]\w*)\s+(?i:rồi\s+gán)\s+\1\s*=\s*(-?\d{1,9})\s+(?i:qua view)\b", question)
    if len(maps) != 2 or maps[0][0] == maps[1][0] or not action:
        return
    names = [name for name, _ in maps]
    order = re.search(r"ChainMap\(\s*(\w+)\s*,\s*(\w+)\s*\)", question)
    if order:
        if set(order.groups()) != set(names):
            return
        names = list(order.groups())
    elif "chainmap(" in question.casefold() or "tra lần lượt qua từng từ điển" not in question.casefold():
        return
    try:
        mapping = {name: ast.literal_eval(literal) for name, literal in maps}
    except (ValueError, SyntaxError):
        return
    if any(type(d) is not dict or any(type(k) is not str or type(v) is not int for k, v in d.items())
           for d in mapping.values()):
        return
    key = action[1]
    for name in names:
        if key in mapping[name]:
            before = mapping[name][key]
            mapping[names[0]][key] = int(action[2])
            return {f"đọc {key} trước khi gán": before, "từ điển sau khi gán": mapping}


_INTEGER = r"[+-]?(?:0|[1-9][0-9]{0,7})"
_INTEGER_LIST = rf"\[\s*(?:{_INTEGER}(?:\s*,\s*{_INTEGER}){{0,15}}\s*,?\s*)?\]"
_ACCUMULATE_CALL = re.compile(
    rf"\bitertools\.accumulate\(\s*(?P<items>{_INTEGER_LIST})\s*"
    rf"(?:,\s*(?:func\s*=\s*)?(?P<op>max|min|operator\.add|operator\.mul)\s*)?"
    rf",\s*initial\s*=\s*(?P<initial>{_INTEGER})\s*,?\s*\)"
)
_ACCUMULATE_DESCRIPTION = re.compile(
    rf"\bVới itertools\.accumulate,\s*nếu lấy (?P<op>max|min) lần lượt cho "
    rf"(?P<items>{_INTEGER_LIST})\s+và truyền initial\s*=\s*(?P<initial>{_INTEGER})\s+thì bộ lặp",
    re.IGNORECASE,
)


def _accumulate(question):
    matches = list(_ACCUMULATE_CALL.finditer(question))
    if not matches:
        matches = list(_ACCUMULATE_DESCRIPTION.finditer(question))
    if len(matches) != 1 or len(re.findall(r"\baccumulate\b", question, re.I)) != 1:
        return
    match = matches[0]
    values = [int(value) for value in re.findall(_INTEGER, match["items"])]
    initial = int(match["initial"])
    name = match["op"] or "operator.add"
    function = {"max": max, "min": min, "operator.add": operator.add, "operator.mul": operator.mul}[name]
    output = list(accumulate(values, function, initial=initial))
    return {"input": values, "func": name, "initial": initial, "dãy giá trị": output, "số giá trị": len(output)}


def _divmod(question):
    operands = re.findall(rf"(?<![\w.])(?:builtins\.)?divmod\(\s*({_INTEGER})\s*,\s*({_INTEGER})\s*\)", question)
    if len(operands) == 1 and len(re.findall(r"\bdivmod\b", question)) == 1:
        numerator, divisor = map(int, operands[0])
        if divisor:
            quotient, remainder = divmod(numerator, divisor)
            return {f"divmod({numerator}, {divisor})": repr((quotient, remainder)),
                    "dấu của số dư": "âm" if remainder < 0 else "dương" if remainder > 0 else "bằng 0"}


def _rsplit(question):
    quoted = r"""(["'])([^"'\\\r\n]{0,80})\1"""
    separator = r"""(["'])([^"'\\\r\n]{1,20})\3"""
    match = re.search(r"\bstr\.rsplit\s+áp dụng (?:lên|cho)\s+" + quoted
                      + r"\s+với sep\s*=\s*" + separator + rf"\s+và maxsplit\s*=\s*({_INTEGER})(?=\s+trả\b)",
                      question, re.IGNORECASE)
    if match and len(re.findall(r"\brsplit\b", question, re.IGNORECASE)) == 1:
        text, sep, limit = match[2], match[4], int(match[5])
        return {f"{text!r}.rsplit({sep!r}, {limit})": repr(text.rsplit(sep, limit))}


def _zip_strict(question):
    match = re.search(r"\bhai danh sách\s*(\[[^\[\]\r\n]{0,100}\])\s*và\s*"
                      r"(\[[^\[\]\r\n]{0,100}\])\s*,\s*ép zip thành list\b", question, re.IGNORECASE)
    if not match or "mặc định" not in question.casefold() or not re.search(r"\bstrict\s*=\s*True\b", question):
        return
    try:
        left, right = (ast.literal_eval(item) for item in match.groups())
    except (SyntaxError, ValueError):
        return
    if any(type(item) not in (str, int) for item in left + right):
        return
    output = repr(list(zip(left, right)))
    return {"list(zip(...))": output,
            "list(zip(..., strict=True))": output if len(left) == len(right) else "ValueError"}


def counter_subtract_example(question, versions, evidence):
    """Read a direct Counter assignment followed by one subtract and total call."""
    match = re.search(r"\b(?P<name>[A-Za-z_]\w*)\s*=\s*collections\.Counter\(\s*(?P<initial>\{[^{}]{0,150}\})"
                      r"\s*\)\.\s*(?i:sau)\s+(?P=name)\.subtract\(\s*(?P<delta>\{[^{}]{0,150}\})\s*\),"
                      r"\s*(?i:số đếm)\b[^.!?;]*[.?]\s*(?P=name)\.total\(\)\s+(?i:bằng|là)\b", question)
    if not match or len(re.findall(r"\.subtract\s*\(", question)) != 1:
        return
    try:
        initial, delta = (ast.literal_eval(match[field]) for field in ("initial", "delta"))
    except (SyntaxError, ValueError):
        return
    if any(type(mapping) is not dict or any(type(key) is not str or type(value) is not int
           for key, value in mapping.items()) for mapping in (initial, delta)):
        return
    introduced = list(delta.keys() - initial.keys())
    proof = {
        "subtract": ("collections.Counter.subtract", "subtracts counts instead of replacing them"),
        "total": ("collections.Counter.total", "compute the sum of the counts"),
    }
    if introduced:
        proof["missing"] = ("collections.Counter", "count of a missing element is zero")
    citations = {}
    for version in versions:
        available = [e for e in evidence if e["evidence_role"] == "ordinary" and eligible(e, version)]
        sources = {}
        for kind, (api, phrase) in proof.items():
            source = next((e for e in available if e["url"].endswith("#" + api)
                           and phrase in " ".join(chunk_body(e).casefold().split())), None)
            if source is None:
                return
            sources[kind] = source["chunk_id"]
        citations[version] = sources
    counts = {key: initial.get(key, 0) - delta.get(key, 0) for key in dict.fromkeys([*initial, *delta])}
    return {"variable": match["name"], "counts": counts, "new_keys": sorted(introduced),
            "total": sum(counts.values()), "citations": citations}


def _exp2_example(question, versions, evidence):
    calls = re.findall(rf"\bmath\.exp2\(\s*({_INTEGER})\s*\)", question)
    if len(calls) != 1 or not -20 <= int(calls[0]) <= 20:
        return
    sources = {e["source_version"]: e["chunk_id"] for e in evidence
               if e["evidence_role"] == "ordinary" and e["source_version"] in versions
               and e["url"].endswith("#math.exp2")
               and "return 2 raised to the power x" in " ".join(chunk_body(e).casefold().split())}
    if sources:
        return {"call": f"math.exp2({calls[0]})", "result": 2.0 ** int(calls[0]), "citations": sources}


def fill_direct_exp2(question, versions, evidence):
    """Recover a declined direct evaluation only when every version has a rule."""
    if not re.fullmatch(rf"(?:Trong Python 3\.1[01],\s*)?math\.exp2\(\s*{_INTEGER}\s*\)\s+"
                        r"(?:trả về|cho)\s+(?:giá trị bao nhiêu|kết quả gì|bao nhiêu)\s*\?",
                        question.strip(), re.IGNORECASE):
        return
    example = _exp2_example(question, versions, evidence)
    if example and set(example["citations"]) == set(versions):
        return {"claim_id": "c1", "text": f"{example['call']} trả về {example['result']!r}.",
                "applies_to": list(versions), "evidence_ids": list(example["citations"].values())}


def exp2_comparison_claims(question, versions, evidence):
    """Return None for other questions, [] when unsupported, or the grounded claims."""
    match = re.fullmatch(r"math\.exp2 có (?:trong|ở) Python 3\.1[01] và (?:Python )?3\.1[01] không\?\s*"
                         rf"(?:Ở bản có hàm,\s*)?math\.exp2\(\s*({_INTEGER})\s*\)\s+"
                         r"(?:trả(?: về)?|cho) (?:giá trị bao nhiêu|kết quả gì|bao nhiêu|gì)\s*\?",
                         question.strip(), re.IGNORECASE)
    if not match or set(versions) != {"3.10", "3.11"} or not -20 <= int(match[1]) <= 20:
        return None
    history = next((item for item in evidence if item["evidence_role"] == "history_note"
                    and item["source_version"] == "3.11" and eligible(item, "3.10")
                    and item["url"].endswith("#math.exp2")
                    and re.fullmatch(r"math\.exp2\(x\)\s+New in version 3\.11\.", item["text"].strip())), None)
    example = _exp2_example(question, ["3.11"], evidence)
    if not history or not example:
        return []
    return [
        {"claim_id": "c1", "text": "math.exp2 chưa có trong Python 3.10.",
         "applies_to": ["3.10"], "evidence_ids": [history["chunk_id"]]},
        {"claim_id": "c2", "text": f"{example['call']} trả về {example['result']!r}.",
         "applies_to": ["3.11"], "evidence_ids": [example["citations"]["3.11"]]},
    ]


def exp2_literal_verdict(claim, evidence_by_id):
    match = re.fullmatch(rf"(math\.exp2\({_INTEGER}\))\s+(?:trả về|cho kết quả)\s+"
                         r"([+-]?[0-9]{1,8}(?:\.[0-9]{1,30})?(?:e-\d{{1,2}})?)[.]?", claim["text"].strip())
    if not match:
        return
    versions = claim["applies_to"]
    example = _exp2_example(match[1], versions, [evidence_by_id[eid] for eid in claim["evidence_ids"]])
    if example and set(example["citations"]) == set(versions):
        result = example["result"]
        return {"label": "supported" if float(match[2]) == result else "contradicted",
                "evidence_ids": list(example["citations"].values()),
                "reason": f"Theo quy tắc 2 lũy thừa x, {match[1]} cho kết quả {result!r}."}


def worked_examples(question, versions, evidence):
    rules = (
        ("math.trunc", ("rounds toward 0",), _trunc),
        ("base64.b64decode", ("discarded prior to the padding check", "result in a binascii.error"), _decode),
        ("collections.ChainMap", ("lookups search the underlying mappings successively",
                                 "writes, updates, and deletions only operate on the first mapping"), _chainmap),
        ("itertools.accumulate", ("total = initial", "yield total for element in it:",
                                 "total = func(total, element) yield total"), _accumulate),
        ("divmod", ("integers, the result is the same as (a // b, a % b)",), _divmod),
        ("str.rsplit", ("using sep as the delimiter string", "at most maxsplit splits are done, the rightmost ones"), _rsplit),
        ("zip", ("stops when the shortest iterable", "raises a valueerror if one iterable is exhausted before the others",
                 "returns an iterator of tuples"), _zip_strict),
    )
    examples = {}
    for api, rules_for_api, evaluate in rules:
        docs = [e for e in evidence if e["url"].endswith("#" + api)]
        if not docs:
            continue
        outputs = evaluate(question)
        if not outputs:
            continue
        for version in versions:
            version_docs = [e for e in docs if eligible(e, version)]
            if api in ("itertools.accumulate", "zip"):
                # The initial yield and update loop can span two source chunks.
                bodies = list(contiguous_passages(version_docs))
            else:
                bodies = [e["text"] for e in version_docs]
            normalized = [" ".join(body.casefold().split()) for body in bodies]
            if not all(any(rule in body for body in normalized) for rule in rules_for_api):
                break
            if api == "itertools.accumulate":
                if not any(all(rule in body for rule in rules_for_api) for body in normalized):
                    break
                if outputs["func"] == "operator.add" and not any(
                    "func=operator.add" in body or "default operation of addition" in body for body in normalized
                ):
                    break
        else:
            examples[api] = outputs
    counter = counter_subtract_example(question, versions, evidence)
    if counter:
        examples["collections.Counter"] = counter
    exp2 = _exp2_example(question, versions, evidence)
    if exp2:
        examples["math.exp2"] = exp2
    return examples


def chainmap_read_gap(question, versions, claims, evidence):
    """Catch write-only drafts for a grounded read-then-write question."""
    if not re.search(r"\bđọc\b", question, re.I):
        return
    example = worked_examples(question, versions, evidence).get("collections.ChainMap")
    if not example:
        return
    read, value = next(iter(example.items()))
    for version in versions:
        text = " ".join(c["text"] for c in claims if version in c["applies_to"]).casefold()
        # Only veto a recognizable write explanation. Prose answers, including
        # number words or a reference to the value in another mapping, can be
        # assessed by the semantic verifier.
        if not re.search(r"\b(?:gán|ghi|write|assign)\b", text):
            continue
        if re.search(r"(?<![\w.])" + str(value) + r"(?!\w|\.\d)", text):
            continue
        text = re.sub(r"\b(?:hai từ điển|một view)\b", "", text)
        text = text.replace("tra lần lượt qua từng từ điển", "")
        if re.search(r"\b(?:tra|đọc|doc|read|lookups?|returns?|trả về|lấy từ|lấy được|nhận được|"
                     r"ban đầu|trước khi|lúc đầu|initially|before|bằng chữ|không|một|hai|ba|bốn|"
                     r"năm|sáu|bảy|tám|chín|mười)\b", text.replace("không đổi", "")):
            continue
        return {"complete": False, "reason": f"Thiếu kết quả {read} ở Python {version}."}


def trunc_choice_gap(question, versions, claims, evidence):
    """Catch rule-only answers to an explicit choice between two integer results."""
    completions = trunc_choice_completions(question, versions, claims, evidence)
    if completions:
        addition = completions[0]
        return {"complete": False, "reason": "Thiếu kết quả cụ thể cho Python "
                + ", ".join(addition["applies_to"]) + "."}


def trunc_choice_completions(question, versions, claims, evidence):
    """Supply a missing integer only for a grounded, direct truncation choice."""
    choices = re.findall(r"\b(?:trả(?: về)?|ra)\s+([+-]?[0-9]{1,8})\s+(?:hay|hoặc)\s+([+-]?[0-9]{1,8})(?!\w|[.,]\d)",
                         question, re.IGNORECASE)
    if len(choices) != 1:
        return []
    sources = [e for e in evidence if e["url"].endswith("#math.trunc") and e["evidence_role"] == "ordinary"
               and "rounds toward 0" in " ".join(e["text"].casefold().split())]
    example = worked_examples(question, versions, sources).get("math.trunc")
    if not example:
        return []
    call, expected = next(iter(example.items()))
    operand = call.removeprefix("math.trunc(").removesuffix(")")
    if expected not in {int(value) for value in choices[0]}:
        return []
    # Restrict the binding of the two alternatives to this call or to the next
    # sentence with an explicit reference to its result.
    if not re.search(r"(?:\bmath\.trunc\(\s*" + re.escape(operand) + r"\s*\)"
                     r"|(?:^|[.!?])\s*(?:nó|hàm (?:này|đó)))\s+(?:trả(?: về)?|ra)\s+[+-]?\d",
                     question, re.IGNORECASE):
        return []
    missing = []
    for version in versions:
        text = " ".join(c["text"] for c in claims if version in c["applies_to"]).casefold()
        # Leave prose answers and claims that assert a numeric result to the
        # semantic verifier. A completion must not mask a conflicting claim.
        prose = text.replace("số âm", "").replace("số dương", "")
        if re.search(r"\b(?:âm|dương|phương án|đáp án|kết quả|bằng|lấy giá trị|thứ nhất|thứ hai|đầu tiên)\b", prose):
            continue
        values = re.findall(r"(?<![\w.+-])[+-]?[0-9]+(?:[.,][0-9]+)?(?![\w.]|,\d)", text.rstrip("."))
        if any(value not in {"0", "+0", "-0", "3.10", "3.11", operand} for value in values):
            continue
        # Zero can be the answer. Do not mistake the direction "towards zero"
        # for an output of zero, or append a duplicate result.
        if re.search(r"(?:trả(?: về)?|ra|=)\s*[`'\"]?[+-]?\d", text):
            continue
        missing.append(version)
    if not missing:
        return []
    ids = [next(e["chunk_id"] for e in sources if eligible(e, version)) for version in missing]
    return [{"text": f"{call} trả về {expected}.", "applies_to": missing, "evidence_ids": ids}]
