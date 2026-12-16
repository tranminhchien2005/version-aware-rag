"""Compare proposed API leads with budgeted passages using local retrieval signals."""
import json
import re

from ..verification.evidence import adjacent_passages, chunk_body
from ..generation.generate import evidence_for_prompt


def matched_words(item, words):
    tokens = set(re.findall(r"[a-z0-9]+", chunk_body(item).casefold()))
    return {w for w in words if w in tokens or w + "s" in tokens}


def relevance(item, words, ranks):
    coverage = len(matched_words(item, words)) / max(1, len(words))
    rank = ranks.get(item["url"])
    bonus = 0.25 / rank if rank else 0.0
    return item["score"] + 0.5 * coverage + bonus


def rerank(evidence, candidates, terms, version, limit, token_count, diagnostics=None, *, pair_score=None):
    """Admit at most one lead per pass. Never evict part of an adjacent pair."""
    if not candidates:
        return evidence
    words = {w for t in terms for w in re.findall(r"[a-z0-9]+", t.casefold()) if len(w) >= 3}
    ranks = {c["url"]: n for n, c in enumerate(candidates, 1)}
    existing = {c["url"] for c in evidence}
    local = [i for i, c in enumerate(evidence) if version is None or c["source_version"] == version]
    victims = [i for i in local[3:] if evidence[i]["evidence_role"] == "ordinary"
               and not any(adjacent_passages(evidence[i], c) or adjacent_passages(c, evidence[i])
                           for c in evidence)]
    offers = [c for c in candidates if c["url"] not in existing
              and (version is None or c["source_version"] == version)]
    if not offers:
        return evidence
    if pair_score is not None:
        # Compare only replaceable passages, in the same batch as the offers.
        values = pair_score([evidence[i] for i in victims] + offers)
        if diagnostics is not None:
            diagnostics.setdefault("cross_scores", []).append(values)
        def value(item):
            return values[item["chunk_id"]]
        margin = 0.5
    else:
        def value(item):
            return relevance(item, words, ranks)
        margin = 0.05
    scores = {i: value(evidence[i]) for i in victims}
    victims.sort(key=lambda i: (scores[i], -i))
    offers.sort(key=value, reverse=True)
    for item in offers:
        score = value(item)
        for i in [None, *victims]:
            if i is not None:
                if score <= scores[i] + margin:
                    break
                # A high API rank alone must not displace a multi-term match.
                matched = matched_words(evidence[i], words)
                if pair_score is None and len(matched) >= 2 and not matched <= matched_words(item, words):
                    continue
            trial = list(evidence)
            if i is None:
                trial.append(item)
            else:
                trial[i] = item
            cost = token_count(json.dumps(evidence_for_prompt(trial), ensure_ascii=False))
            if cost > limit:
                continue
            if diagnostics is not None:
                diagnostics.setdefault("reranked", []).append({
                    "added": item["chunk_id"], "removed": evidence[i]["chunk_id"] if i is not None else None,
                    "added_score": score, "removed_score": scores[i] if i is not None else None,
                    "tokens": cost})
            return trial
    return evidence
