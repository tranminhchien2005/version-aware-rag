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
