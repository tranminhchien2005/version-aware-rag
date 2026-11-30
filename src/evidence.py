"""Read exact passage bodies and join only contiguous spans from one source."""


def chunk_body(chunk):
    if chunk.get("parent_start") is not None and chunk.get("parent_end") is not None:
        size = chunk["parent_end"] - chunk["parent_start"]
        if size > 0:
            return chunk["text"][-size:]
    return chunk["text"].partition("\n")[2] or chunk["text"]


def contiguous_passages(chunks):
    groups = {}
    for chunk in chunks:
        if not chunk.get("parent_id") or chunk.get("parent_start") is None or chunk.get("parent_end") is None:
            yield chunk_body(chunk)
            continue
        key = (chunk["source_version"], chunk["url"], chunk.get("source_id"), chunk["parent_id"], chunk.get("source_sha256"))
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
