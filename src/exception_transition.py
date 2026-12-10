"""Refute a current new-exception claim only from an explicit future transition."""
from __future__ import annotations

import ast
import builtins
import re
from urllib.parse import urlsplit

from .evidence import chunk_body


CALL = r"[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*\([^()\n]*\)"
CURRENT_EXCEPTION = re.compile(
    r"^(?P<inputs>"+CALL+r"(?:\s*(?:,|và|and|hoặc|or)\s*"+CALL+r")*)\s+"
    r"(?:hiện(?:\s+tại)?|currently|now)\s+(?:đều\s+)?(?:gây|ném|raises?|throws?)\s+"
    r"(?P<exception>[A-Z]\w*(?:Error|Exception))\b(?P<tail>.*)$", re.I)
TRANSITION = re.compile(
    r"(?:Deprecated since version \d+\.\d+\s*:\s*)?"
    r"The exception raised for (?P<scope>.+?) will be changed from "
    r"(?P<old>[A-Z]\w*(?:Error|Exception)) to (?P<new>[A-Z]\w*(?:Error|Exception))\s*\.", re.S)
CONDITIONAL_SCOPE = re.compile(r"\b(?:future|if|when|after|before|once|would|could|may|might|will|next)\b",re.I)


def _calls(text, anchor):
    """Canonicalize literal example calls without evaluating any source code."""
    result=set()
    for match in re.finditer(CALL,text):
        try:
            call=ast.parse(match.group(),mode='eval').body
            function=ast.unparse(call.func)
            if function not in (anchor,anchor.rsplit('.',1)[-1]) or call.keywords:
                return None
            if not all(isinstance(arg,ast.Constant) or
                       (isinstance(arg,ast.UnaryOp) and isinstance(arg.op,(ast.UAdd,ast.USub)) and isinstance(arg.operand,ast.Constant))
                       for arg in call.args):
                return None
            result.add(tuple(ast.dump(arg) for arg in call.args))
        except (SyntaxError,ValueError,AttributeError):
            return None
    return result or None


def documented_transition(question, passage):
    """Read an explicit exception transition for the literal calls in a question."""
    anchor = urlsplit(passage["url"]).fragment
    asked = _calls(question, anchor) if anchor else None
    if not asked or passage["evidence_role"] != "ordinary":
        return None
    for paragraph in passage["text"].split("\n\n"):
        transition = TRANSITION.fullmatch(" ".join(paragraph.split()))
        if not transition or CONDITIONAL_SCOPE.search(transition["scope"]):
            continue
        examples = _calls(transition["scope"], anchor)
        if examples and asked <= examples:
            return {"current_exception": transition["old"], "future_exception": transition["new"],
                    "quote": paragraph, "evidence_id": passage["chunk_id"]}
    return None


def future_exception_issue(claim,evidence_by_id):
    """Use only the same-version ordinary citations and explicitly named inputs.

    This is a narrow contradiction check, never a supported verdict. An opaque
    type name, an unknown condition, a different call, or a future-only warning
    without an old exception stays with semantic verification.
    """
    current=CURRENT_EXCEPTION.fullmatch(claim['text'].strip())
    if not current:
        return None
    tail=current['tail'].strip().rstrip('.').strip()
    if tail and not re.fullmatch(r"(?:vì đã deprecated từ|because deprecated since)\s+\d+\.\d+",tail,re.I):
        return None
    docs=[evidence_by_id[cid] for cid in claim['evidence_ids']]
    anchors={urlsplit(d['url']).fragment for d in docs}
    if not docs or len(anchors)!=1 or not next(iter(anchors)):
        return None
    proof=[]; transitions=[]
    for d in docs:
        cid=d['chunk_id']
        if d['evidence_role']!='ordinary' or d['source_version'] not in claim['applies_to']:
            return None
        anchor=urlsplit(d['url']).fragment
        if not anchor:
            continue
        transition=TRANSITION.fullmatch(' '.join(chunk_body(d).split()))
        if not transition or CONDITIONAL_SCOPE.search(transition['scope']):
            return None
        # Built-in exception inheritance matters: raising a subclass is not a
        # counterexample to a claim that the broader parent exception is raised.
        old=getattr(builtins,transition['old'],None)
        new=getattr(builtins,transition['new'],None)
        if (not isinstance(old,type) or not isinstance(new,type)
                or not issubclass(old,BaseException) or not issubclass(new,BaseException)
                or issubclass(old,new) or current['exception']!=transition['new']):
            return None
        inputs=_calls(current['inputs'],anchor)
        examples=_calls(transition['scope'],anchor)
        if not inputs or not examples or not inputs<=examples:
            return None
        proof.append(cid)
        transitions.append(dict(source_version=d['source_version'],current_exception=transition['old'],
            future_exception=transition['new'],input_scope=transition['scope']))
    if proof:
        return dict(label='contradicted',evidence_ids=proof,exception_transition_rule='current_type_is_not_future_type',
            exception_transitions=transitions,
            reason='Nguồn cùng phiên bản nêu rõ ngoại lệ sẽ đổi từ '+transitions[0]['current_exception']+' sang '
                +transitions[0]['future_exception']+' cho đúng các đầu vào này; claim đã gán ngoại lệ tương lai cho hiện tại.')
    return None
