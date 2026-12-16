"""Evaluate bounded literal examples against rules in the supplied Python docs."""
import ast
import math
import operator
import re
from dataclasses import dataclass
from itertools import compress, dropwhile, takewhile, zip_longest
from urllib.parse import urlsplit

from ..verification.evidence import adjacent_passages, chunk_body


_PAGES = {
    "math.sqrt": "math",
    "math.isqrt": "math",
    "str.partition": "stdtypes",
    "str.rpartition": "stdtypes",
    "itertools.takewhile": "itertools",
    "itertools.dropwhile": "itertools",
    "itertools.compress": "itertools",
    "itertools.zip_longest": "itertools",
}
_ITERATORS = {
    "itertools.takewhile": takewhile,
    "itertools.dropwhile": dropwhile,
    "itertools.compress": compress,
    "itertools.zip_longest": zip_longest,
}
_COMPARISONS = {
    ast.Lt: operator.lt, ast.LtE: operator.le, ast.Gt: operator.gt, ast.GtE: operator.ge,
    ast.Eq: operator.eq, ast.NotEq: operator.ne,
}
_ISQRT_RULE = "floor of the exact square root of n"
_TAKE_RULE = "returns elements from the iterable as long as the predicate is true"
_DROP_RULE = "drops elements from the iterable as long as the predicate is true; afterwards, returns every element"
_COMPRESS_RULES = ("have a corresponding element in selectors that evaluates to true",
                   "stops when either the data or selectors iterables has been exhausted")
_ZIP_RULES = ("aggregates elements from each of the iterables",
              "missing values are filled-in with fillvalue",
              "iteration continues until the longest iterable is exhausted",
              "yield tuple(values)")
_DEFAULT_FILL_RULE = "fillvalue defaults to none"

_CALL_NAME = "|".join(map(re.escape, _PAGES))
_STRING = r"""(?:'(?:[^'\\\r\n]|\\[^\r\n]){0,96}'|"(?:[^"\\\r\n]|\\[^\r\n]){0,96}")"""
_ARG_TEXT = rf"""(?:{_STRING}|[^'"()\r\n]){{0,360}}"""
_CALL = rf"(?:(?:{_CALL_NAME})\(\s*{_ARG_TEXT}\)|{_STRING}\s*\.\s*r?partition\(\s*{_ARG_TEXT}\))"
_EXPRESSION = rf"(?:list\(\s*{_CALL}\s*\)|{_CALL})"
_QUESTION_CALL = re.compile(
    rf"(?<![\w.])(?P<call>{_EXPRESSION})[\x60]?\s+"
    r"(?i:trả(?: về)?|cho|phát ra|sinh ra|bằng)\s+"
    r"(?i:gì|bao nhiêu|kết quả gì|giá trị (?:gì|nào|bao nhiêu)|(?:danh sách|bộ ba|cặp|dãy) nào|"
    r"(?:các )?(?:phần tử|tuple) nào(?:,?\s+theo thứ tự)?|"
    r"[+-]?[0-9]{1,18}\s+(?:hay|hoặc)\s+[+-]?[0-9]{1,18})\s*\?"
)
_CLAIM_CALL = re.compile(
    rf"[\x60]?(?P<call>{_EXPRESSION})[\x60]?\s*(?P<verb>trả về|cho kết quả|phát ra|sinh ra|bằng|==|=)\s*"
    r"(?P<result>[^\r\n]{1,450}?)\s*\.?"
)
_TAKE_DROP_QUESTION = re.compile(
    r"\bvới điều kiện (?P<condition>[a-zA-Z_][a-zA-Z_0-9]*\s*(?:<=|>=|==|!=|<|>)\s*[+-]?[0-9]{1,18})"
    r"\s+và dãy (?P<items>\[[0-9,+\-\s]{0,150}\]),\s*"
    r"itertools\.takewhile và itertools\.dropwhile mỗi (?:cái|hàm) phát ra dãy nào\s*\?",
    re.IGNORECASE,
)
_PARTITION_QUESTION = re.compile(
    rf"\bvới chuỗi (?P<text>{_STRING}) không có dấu gạch ngang,\s*"
    r"str\.partition và str\.rpartition trả về bộ ba nào\s*\?",
    re.IGNORECASE,
)
_SQRT_CHECK = re.compile(
    r"(?:(?i:trong Python) (?P<version>3\.1[01]),\s*)?"
    r"(?P<call>math\.sqrt\(\s*(?:0|[1-9][0-9]{0,14})\s*\))\s+"
    r"(?i:(?:có )?trả về [+-]?[0-9]{1,15}(?:\.[0-9]{1,15})? (?:đúng )?không)\s*\?"
)
_ISQRT_QUESTION = re.compile(
    r"(?:Trong Python 3\.1[01],\s*)?"
    r"(?P<call>math\.isqrt\(\s*(?:0|[1-9][0-9]{0,17})\s*\))\s+"
    r"(?:(?:trả(?: về)?|cho) (?:giá trị bao nhiêu|kết quả gì|gì|bao nhiêu)"
    r"|trả(?: về)? (?P<left>[0-9]{1,18}) (?:hay|hoặc) (?P<right>[0-9]{1,18}))\s*\?",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class _Evaluation:
    api: str
    result: object
    rules: tuple[str, ...]


def _scalar(value):
    return (value is None or type(value) is bool or (type(value) is int and abs(value) < 10**18)
            or (type(value) is str and len(value) <= 96))


def _sequence(value):
    return (type(value) is str and len(value) <= 16
            or type(value) in (list, tuple) and len(value) <= 16 and all(map(_scalar, value)))


def _predicate(node):
    """Compile one integer comparison without evaluating arbitrary Python."""
    if not isinstance(node, ast.Lambda):
        return
    parameters = node.args
    if (len(parameters.args) != 1 or parameters.posonlyargs or parameters.kwonlyargs
            or parameters.defaults or parameters.vararg or parameters.kwarg):
        return
    condition = node.body
    if (not isinstance(condition, ast.Compare) or len(condition.ops) != 1
            or not isinstance(condition.left, ast.Name) or condition.left.id != parameters.args[0].arg):
        return
    compare = _COMPARISONS.get(type(condition.ops[0]))
    bound = ast.literal_eval(condition.comparators[0])
    if compare and type(bound) is int and _scalar(bound):
        return lambda value: compare(value, bound)


def _evaluate_iterator(api, call):
    iterator = _ITERATORS[api]
    if iterator in (takewhile, dropwhile):
        if len(call.args) != 2 or call.keywords:
            return
        predicate = _predicate(call.args[0])
        values = ast.literal_eval(call.args[1])
        if predicate and _sequence(values) and all(type(value) is int for value in values):
            rule = _TAKE_RULE if iterator is takewhile else _DROP_RULE
            return _Evaluation(api, list(iterator(predicate, values)), (rule,))
        return

    sequences = [ast.literal_eval(arg) for arg in call.args]
    if not all(map(_sequence, sequences)):
        return
    if iterator is compress:
        if len(sequences) == 2 and not call.keywords:
            return _Evaluation(api, list(compress(*sequences)), _COMPRESS_RULES)
    elif 2 <= len(sequences) <= 4:
        if not call.keywords:
            return _Evaluation(api, list(zip_longest(*sequences)), (*_ZIP_RULES, _DEFAULT_FILL_RULE))
        if len(call.keywords) == 1 and call.keywords[0].arg == "fillvalue":
            fill = ast.literal_eval(call.keywords[0].value)
            if _scalar(fill):
                return _Evaluation(api, list(zip_longest(*sequences, fillvalue=fill)), _ZIP_RULES)


def _evaluate_partition(api, args):
    if len(args) != 2 or not all(type(value) is str and _scalar(value) for value in args) or not args[1]:
        return
    text, separator = args
    reverse = api == "str.rpartition"
    if separator in text:
        occurrence = "last" if reverse else "first"
        rules = (f"split the string at the {occurrence} occurrence of sep",
                 "the part before the separator, the separator itself, and the part after the separator")
    else:
        order = ("two empty strings, followed by the string itself" if reverse
                 else "the string itself, followed by two empty strings")
        rules = (f"if the separator is not found, return a 3-tuple containing {order}",)
    result = text.rpartition(separator) if reverse else text.partition(separator)
    return _Evaluation(api, result, rules)


def _evaluate(expression):
    try:
        call = ast.parse(expression, mode="eval").body
        materialized = (isinstance(call, ast.Call) and isinstance(call.func, ast.Name) and call.func.id == "list"
                        and not call.keywords and len(call.args) == 1)
        if materialized:
            call = call.args[0]
        if not isinstance(call, ast.Call) or not isinstance(call.func, ast.Attribute):
            return
        receiver = call.func.value
        if isinstance(receiver, ast.Name):
            api = f"{receiver.id}.{call.func.attr}"
            if api in _ITERATORS:
                return _evaluate_iterator(api, call)
            if materialized or call.keywords:
                return
            args = [ast.literal_eval(arg) for arg in call.args]
            if api == "math.sqrt" and len(args) == 1 and type(args[0]) is int and 0 <= args[0] < 10**15:
                # Only exact roots of exactly representable integers.
                if math.isqrt(args[0]) ** 2 == args[0]:
                    return _Evaluation(api, math.sqrt(args[0]), ("return the square root of x",))
            if api == "math.isqrt" and len(args) == 1 and type(args[0]) is int and 0 <= args[0] < 10**18:
                return _Evaluation(api, math.isqrt(args[0]), (_ISQRT_RULE,))
            if api in ("str.partition", "str.rpartition"):
                return _evaluate_partition(api, args)
        elif (not materialized and not call.keywords and call.func.attr in ("partition", "rpartition")
              and isinstance(receiver, ast.Constant)):
            return _evaluate_partition(f"str.{call.func.attr}",
                                       [receiver.value, *(ast.literal_eval(arg) for arg in call.args)])
    except (SyntaxError, ValueError):
        # The example may contain arbitrary syntax, but only literals and the
        # single comparison above are interpreted.
        return


def _proof_ids(phrase, passages):
    for item, body in passages:
        if phrase in " ".join(body.casefold().split()):
            return [item["chunk_id"]]
    for first, left in passages:
        for second, right in passages:
            if adjacent_passages(first, second) and phrase in " ".join((left + right).casefold().split()):
                return [first["chunk_id"], second["chunk_id"]]
    return []


def _citations(evaluation, versions, evidence):
    citations = {}
    for version in versions:
        path = f"/{version}/library/{_PAGES[evaluation.api]}.html"
        passages = [(item, chunk_body(item)) for item in evidence
                    if item["evidence_role"] == "ordinary" and item["source_version"] == version
                    and urlsplit(item["url"]).path == path and urlsplit(item["url"]).fragment == evaluation.api]
        proofs = [_proof_ids(rule, passages) for rule in evaluation.rules]
        if not all(proofs):
            return {}
        citations[version] = list(dict.fromkeys(chunk_id for proof in proofs for chunk_id in proof))
    return citations


def _question_calls(question):
    if match := _SQRT_CHECK.fullmatch(question.strip()):
        yield match["call"]
    for match in _QUESTION_CALL.finditer(question):
        yield match["call"]
    if match := _TAKE_DROP_QUESTION.search(question):
        variable = re.match(r"\w+", match["condition"])[0]
        for api in ("itertools.takewhile", "itertools.dropwhile"):
            yield f"{api}(lambda {variable}: {match['condition']}, {match['items']})"
    if match := _PARTITION_QUESTION.search(question):
        try:
            text = ast.literal_eval(match["text"])
        except (SyntaxError, ValueError):
            return
        if "-" not in text:
            for api in ("str.partition", "str.rpartition"):
                yield f"{api}({text!r}, '-')"


def literal_examples(question, versions, evidence):
    examples = []
    for call in dict.fromkeys(_question_calls(question)):
        evaluation = _evaluate(call)
        if evaluation and (citations := _citations(evaluation, versions, evidence)):
            examples.append({"call": call, "result": repr(evaluation.result), "citations": citations})
    return examples


def fill_sqrt_check(question, versions, evidence):
    match = _SQRT_CHECK.fullmatch(question.strip())
    if not match or (match["version"] and list(versions) != [match["version"]]):
        return
    evaluation = _evaluate(match["call"])
    if evaluation and (citations := _citations(evaluation, versions, evidence)):
        return {"claim_id": "c1", "text": f"{match['call']} trả về {evaluation.result}.",
                "applies_to": list(versions), "evidence_ids": [eid for ids in citations.values() for eid in ids]}


def fill_direct_isqrt(question, versions, evidence):
    match = _ISQRT_QUESTION.fullmatch(question.strip())
    if not match:
        return
    evaluation = _evaluate(match["call"])
    if not evaluation:
        return
    if match["left"] is not None and evaluation.result not in (int(match["left"]), int(match["right"])):
        return
    if citations := _citations(evaluation, versions, evidence):
        return {"claim_id": "c1", "text": f"{match['call']} trả về {evaluation.result}.",
                "applies_to": list(versions), "evidence_ids": [eid for ids in citations.values() for eid in ids]}


def _same_value(value, expected):
    if type(value) is not type(expected):
        return False
    if type(expected) in (list, tuple):
        return len(value) == len(expected) and all(_same_value(a, b) for a, b in zip(value, expected))
    return value == expected


def literal_verdict(claim, evidence_by_id):
    match = _CLAIM_CALL.fullmatch(claim["text"].strip())
    if not match:
        return
    evaluation = _evaluate(match["call"])
    if not evaluation:
        return
    try:
        result = ast.literal_eval(match["result"].strip().strip("\x60"))
    except (SyntaxError, ValueError):
        return
    if evaluation.api in _ITERATORS and not match["call"].startswith("list("):
        # An emitted element is distinct from a materialized sequence.
        if match["verb"] not in ("phát ra", "sinh ra") or type(result) is not list:
            return
    cited = [evidence_by_id[eid] for eid in claim["evidence_ids"]]
    if citations := _citations(evaluation, claim["applies_to"], cited):
        label = "supported" if _same_value(result, evaluation.result) else "contradicted"
        return {"label": label, "evidence_ids": [eid for ids in citations.values() for eid in ids],
                "reason": f"Áp dụng quy tắc trong nguồn, kết quả là {evaluation.result!r}."}
