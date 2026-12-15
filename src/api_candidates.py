"""Rank distinct API URLs before selecting evidence passages."""
from collections import Counter

from .api_discovery import discovery_terms
from .vi_translation import translatable


def fuse(rankings, limit=64):
    """Reciprocal rank fusion, counting each URL once per input list."""
    weights = Counter()
    for ranking in rankings:
        for rank, url in enumerate(dict.fromkeys(ranking), 1):
            weights[url] += 1 / (10 + rank)
    return sorted(weights, key=lambda u: (-weights[u], u))[:limit]


class APICandidates:
    def __init__(self, retriever, semantic):
        self.rt = retriever
        self.semantic = semantic

    def proposals(self, question, version, scores, scores_e5, count):
        rt = self.rt
        if scores_e5 is None:
            allowed = rt.version_masks[version].__getitem__ if version else lambda i: True
            ids = rt.discovery.candidates(discovery_terms(question), scores, allowed, limit=len(rt.chunks))
            return list(dict.fromkeys(rt.chunks[i]["url"] for i in ids))[:count]
        return self.rank_scores(question, version, scores, scores_e5)["selective"][:count]

    def select(self, question, version, scores, scores_e5, base, limit):
        rt = self.rt
        urls = self.proposals(question, version, scores, scores_e5, 2)
        # Keep the leading hits, linked pairs, and any existing hit on the selected APIs.
        def protected(i):
            return (rt.chunks[i]["url"] in urls or rt.neighbors.left.get(i) in base
                    or rt.neighbors.right.get(i) in base)
        tail = [i for i in base[limit - 2:] if not protected(i)]
        kept = [i for i in base if i not in tail]
        existing = {rt.chunks[i]["url"] for i in base}
        leads = [rt.fusion_leads[url] for url in urls if url not in existing]
        merged = kept + leads + tail
        return merged[:limit], merged[limit:], urls

    def rank(self, question, version):
        rt = self.rt
        scores = rt.vectors @ rt.embedder.encode([question])[0]
        return self.rank_scores(question, version, scores, self.semantic.scores(question))

    def rank_scores(self, question, version, scores, scores_e5):
        rt = self.rt
        allowed = rt.version_masks[version].__getitem__ if version else lambda i: True
        # Use the best passage of each API. Long APIs cannot claim several slots.
        best = {}
        for (_, url, _), ids in rt.fact_index.sections.items():
            for i in ids:
                if allowed(i):
                    best[url] = max(best.get(url, -float("inf")), float(scores[i]))
        lexical = rt.discovery.candidates(discovery_terms(question), scores, allowed, limit=len(rt.chunks))
        e5 = self.semantic.candidates(scores_e5, allowed, limit=len(rt.chunks))
        def unique(ids):
            return list(dict.fromkeys(rt.chunks[i]["url"] for i in ids))[:64]
        rankings = {"terms": unique(lexical),
                    "minilm": sorted(best, key=lambda u: (-best[u], u))[:64],
                    "e5": unique(e5)}
        rankings["fusion"] = fuse(rankings.values())
        rankings["selective"] = rankings["fusion"] if translatable(question) else rankings["terms"]
        return rankings
