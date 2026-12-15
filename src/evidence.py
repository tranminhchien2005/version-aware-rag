"""Read exact passage bodies and join only contiguous spans from one source."""


def chunk_body(chunk):
    if chunk.get("parent_start") is not None and chunk.get("parent_end") is not None:
        size = chunk["parent_end"] - chunk["parent_start"]
        if size > 0:
            return chunk["text"][-size:]
    return chunk["text"].partition("\n")[2] or chunk["text"]


def _passage_identity(chunk):
    return (chunk["source_version"], chunk["url"], chunk.get("source_id"), chunk.get("parent_id"),
            chunk.get("source_sha256"))


def adjacent_passages(first, second):
    """Check ordered spans against the same original document and section."""
    first_start, first_end = first.get("parent_start"), first.get("parent_end")
    second_start, second_end = second.get("parent_start"), second.get("parent_end")
    return (all(type(offset) is int for offset in (first_start, first_end, second_start, second_end))
            and 0 <= first_start < first_end == second_start < second_end
            and bool(first.get("source_id") and first.get("parent_id") and first.get("source_sha256"))
            and _passage_identity(first) == _passage_identity(second))


class PassageNeighbors:
    """Index exact spans independently of storage order and repeated prefixes."""

    def __init__(self, chunks):
        self.chunks = chunks
        self.left, self.right = {}, {}
        starts = {}
        for i, c in enumerate(chunks):
            if (c["evidence_role"] == "ordinary" and not c.get("atomic_version_note")
                    and type(c.get("parent_start")) is int):
                starts[(_passage_identity(c), c["parent_start"])] = i
        for (identity, _), i in starts.items():
            c = chunks[i]
            j = starts.get((identity, c.get("parent_end")))
            if j is not None and adjacent_passages(c, chunks[j]):
                self.right[i] = j
                self.left[j] = i

    def detail_links(self, seeds, terms):
        """Find a standalone detail two spans ahead, without joining across the gap."""
        import re
        selected = set(seeds)
        links = {}
        def score(i):
            body = " " + " ".join(re.findall(r"\w+", chunk_body(self.chunks[i]).casefold())) + " "
            return sum(len(t.split()) + int(t in {"negative", "zero", "default", "empty"})
                       for t in terms if f" {t} " in body)

        for seed in seeds:
            middle = self.right.get(seed)
            detail = self.right.get(middle)
            if (detail is None or middle in selected or detail in selected
                    or self.chunks[seed]["parent_start"] != 0):
                continue
            text = chunk_body(self.chunks[detail]).lstrip()
            if not text or not text[0].isupper():
                continue
            weight = score(detail)
            if weight >= 2 and weight > score(middle):
                links[detail] = seed
        return links

    def order_details(self, selected, links, *, single_version):
        """Give an unfinished signature its description before competing API leads."""
        immediate = {}
        if single_version:
            for detail, seed in links.items():
                first = chunk_body(self.chunks[seed]).strip()
                middle = chunk_body(self.chunks[self.right[seed]])
                if ("\n" not in first and first.count("(") > first.count(")")
                        and ")" in middle):
                    immediate[seed] = detail
        ordered = []
        for i in selected:
            ordered.append(i)
            if i in immediate:
                ordered.append(immediate[i])
        ordered.extend(i for i, seed in links.items() if seed not in immediate)
        return ordered

    def candidates(self, seeds, terms):
        """Fill single gaps first, then prioritize relevant sentence continuations."""
        import re
        selected = set(seeds)
        priority = {}
        for rank, seed in enumerate(seeds):
            for direction, link in enumerate((self.right, self.left)):
                i = link.get(seed)
                if i is None or i in selected:
                    continue
                left, right = (seed, i) if direction == 0 else (i, seed)
                tail = chunk_body(self.chunks[left]).rstrip()[-1:]
                head = chunk_body(self.chunks[right]).lstrip()[:1]
                split = bool(tail and tail not in ".!?" and head.islower())
                bridge = self.left.get(i) in selected and self.right.get(i) in selected
                body = " " + " ".join(re.findall(r"\w+", chunk_body(self.chunks[i]).casefold())) + " "
                matches = sum(len(term.split()) for term in terms if f" {term} " in body)
                key = (not bridge, -matches, not split, direction, rank)
                priority[i] = min(key, priority.get(i, key))
        return sorted(priority, key=priority.get)


def contiguous_passages(chunks):
    groups = {}
    for chunk in chunks:
        if not chunk.get("parent_id") or chunk.get("parent_start") is None or chunk.get("parent_end") is None:
            yield chunk_body(chunk)
            continue
        key = _passage_identity(chunk)
        groups.setdefault(key, []).append(chunk)
    for group in groups.values():
        previous_end = None
        text = ""
        for chunk in sorted(group, key=lambda c: c.get("parent_start", -1)):
            if chunk.get("parent_start") is None or chunk.get("parent_start") != previous_end:
                if text:
                    yield text
                text = ""
            text += chunk_body(chunk)
            previous_end = chunk.get("parent_end")
        if text:
            yield text
