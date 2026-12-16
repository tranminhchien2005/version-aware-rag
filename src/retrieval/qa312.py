"""Retrieve Python 3.12 library definitions independently of frozen A/B/C runs."""
import re
import unicodedata

from ..core.common import ROOT, PILOT_MODULES, DataError, digest, read_json
from .query_terms import described_section, expand_vietnamese_query
from ..core.version_policy import EXPLICIT_VERSION_RE, NEXT_VERSION_RE, VERSION_END


MODULES = PILOT_MODULES
INDEX = ROOT / "data/corpus/qa312/library.json"
BASE = "https://docs.python.org/3.12/library/"
_BARE_OLDER_VERSION = re.compile(r"(?:^\s*|\b(?:trong|bản|trên|từ|ở)\s+)3\.(?:10|11)(?:\.\d+)?" + VERSION_END, re.I)
_JSON_OUTPUT = r"\bjson\b"
_JSON_WRITE = r"\b(?:xuất|ghi|tạo|chuyển|serialize|tuần tự hóa|dump|dumps)\b"
_JSON_UNICODE = r"\b(?:unicode|non-ascii|ngoài ascii|tiếng việt|chữ có dấu|ký tự có dấu|ensure_ascii)\b"
_JSON_NAN = r"\b(?:nan|infinity|giá trị vô cực|số vô cực|allow_nan)\b"
_DESCRIPTIONS = (
    ("itertools.batched", None, (r"\b(?:chia|cắt|gom|tách)\b", r"\b(?:nhóm|lô|mẻ|batch)\b",
                                r"\b(?:iterable|iterator|phần tử|dãy|luồng|danh sách)\b")),
    ("json.dumps", "ensure_ascii", (_JSON_OUTPUT, _JSON_WRITE, _JSON_UNICODE)),
    ("json.dumps", "allow_nan", (_JSON_OUTPUT, _JSON_WRITE, _JSON_NAN)),
    ("tomllib.loads", "parse_float", (r"\b(?:toml|tomllib)\b", r"\b(?:đọc|phân tích|parse|giải mã)\b",
                                     r"\b(?:chuỗi|văn bản|nội dung)\b",
                                     r"\b(?:số thực|số thập phân|float|decimal|parse_float)\b")),
    ("math.isqrt", None, (r"\bcăn bậc hai\b", r"\b(?:phần nguyên|căn nguyên|làm tròn xuống)\b")),
)


def _description(question):
    text = " ".join(unicodedata.normalize("NFC", question).casefold().split())
    matches = {}
    shared = described_section(text)
    if shared and shared.partition(".")[0] in MODULES:
        matches[shared] = set()
    for symbol, parameter, cues in _DESCRIPTIONS:
        if not all(re.search(cue, text) for cue in cues):
            continue
        if symbol == "itertools.batched" and shared == "itertools.groupby":
            if not re.search(r"\b(?:mỗi|từng) (?:nhóm|lô) (?:có )?(?:\d+|n)\b|kích thước cố định", text):
                continue
        if symbol == "json.dumps" and re.search(r"\b(?:ra|vào|xuống) (?:một )?(?:tệp|file|tập tin)\b", text):
            symbol = "json.dump"
        parameters = matches.setdefault(symbol, set())
        if parameter:
            parameters.add(parameter)
    if len(matches) == 1:
        return next(iter(matches.items()))
    return None, set()


def load_library(path=INDEX):
    snapshot = read_json(path)
    if not isinstance(snapshot, dict) or snapshot.get("version") != "3.12":
        raise DataError("Kho hỏi đáp Python 3.12 sai phiên bản hoặc checksum.")
    pages = snapshot.get("pages")
    if not isinstance(pages, dict) or digest(pages) != snapshot.get("checksum"):
        raise DataError("Kho hỏi đáp Python 3.12 sai phiên bản hoặc checksum.")
    if set(pages) != set(MODULES):
        raise DataError("Kho Python 3.12 thiếu trang tài liệu.")
    return pages


def _passage(module, symbol, section):
    url = f"{BASE}{module}.html#{symbol}"
    return {"chunk_id": "qa312_" + digest([url, section])[:16], "source_version": "3.12",
            "section": symbol, "module": module, "url": url, "text": section,
            "evidence_role": "ordinary", "history_targets": []}


def _reference(row):
    for paragraph in row["text"].split("\n\n"):
        scope = "behavior"
        parameter = None
        match = re.match(r"Identical to (\w+)\(\)", paragraph)
        if match:
            target = match[1]
        else:
            match = re.search(r"The (?:(\w+) argument has|arguments have)\s+the same meaning as in (\w+)\(\)", paragraph)
            if not match:
                continue
            parameter = match[1]
            scope = "parameters"
            target = match[2]
        return row["section"].rsplit(".", 1)[0] + "." + target, paragraph, scope, parameter
    return None


def lookup(question, pages):
    if not question.strip() or len(question) > 6000:
        raise DataError("Nhập câu hỏi từ 1 đến 6000 ký tự.")
    if _BARE_OLDER_VERSION.search(question):
        return []
    for match in EXPLICIT_VERSION_RE.finditer(question):
        if match[1] != "3.12":
            return []
        end = match.end()
        while following := NEXT_VERSION_RE.match(question, end):
            if following[1] != "3.12":
                return []
            end = following.end()
    tokens = re.findall(r"[a-z_]\w*(?:\.\w+)*", question.casefold())
    named_modules = set(tokens).intersection(pages)
    if "toml" in tokens:
        named_modules.add("tomllib")
    _, hints = expand_vietnamese_query(question, api_hints=True)
    hints = {hint.casefold() for hint in hints}
    described, _ = _description(question)
    candidates = []
    for module, page in pages.items():
        for symbol, section in page["sections"].items():
            full = symbol.casefold()
            short = full.split(".")[-1]
            tail = full.partition(".")[2]
            if full in tokens:
                rank, name = 5, full
            elif tail in tokens and "." in tail:
                rank, name = 5, tail
            elif short in tokens and module in named_modules:
                rank, name = 4, short
            elif symbol == described and (not named_modules or module in named_modules):
                rank, name = 3, full
            elif full in hints:
                rank, name = 2, full
            elif short in tokens and not named_modules:
                rank, name = 1, short
            else:
                continue
            position = tokens.index(name) if name in tokens else len(tokens)
            candidates.append((-rank, position, _passage(module, symbol, section)))
    candidates.sort(key=lambda entry: entry[:2])
    rows = [row for _, _, row in candidates[:5]]
    seen = {row["section"] for row in rows}
    for row in rows.copy():
        if reference := _reference(row):
            symbol = reference[0]
            section = pages[row["module"]]["sections"].get(symbol)
            if section and symbol not in seen:
                rows.append(_passage(row["module"], symbol, section))
                seen.add(symbol)
    return rows


def _documented_links(question, evidence):
    sections = {row["section"]: row for row in evidence}
    described, requested_parameters = _description(question)
    links = []
    for row in evidence:
        reference = _reference(row)
        if not reference or reference[0] not in sections:
            continue
        related, quote, scope, parameter = reference
        target = sections[related]
        link = {"api": row["section"], "related_api": related, "scope_quote": quote, "scope": scope,
                "evidence_ids": [row["chunk_id"], target["chunk_id"]]}
        blocks = target["text"].split("\n\n")
        if scope == "parameters":
            # Only transfer parameters accepted by the referring function.
            signature = row["text"].partition("\n")[0].partition("(")[2].rpartition(")")[0]
            names = {part.strip().partition("=")[0] for part in signature.split(",")}
            if parameter:
                names.intersection_update([parameter])
            else:
                requested = set(re.findall(r"\w+", question.casefold()))
                if row["section"] == described:
                    requested.update(requested_parameters)
                names.intersection_update(requested)
            link["parameter_definitions"] = {
                name: block for block in blocks[1:] for name in sorted(names)
                if re.match(re.escape(name) + r"\s+(?:\(|will be called)", block)}
        elif "Raises:" in blocks:
            conditions = []
            for block in blocks[blocks.index("Raises:") + 1:]:
                if not re.match(r"\w+\s+[–—-]\s+", block):
                    break
                conditions.append(block)
            link["documented_exceptions"] = conditions
        links.append(link)
    return links


def answer(question, evidence, client):
    from ..generation import generate
    from ..verification import verify
    if not evidence:
        return []
    payload = {"question": question, "evidence": generate.evidence_for_prompt(evidence)}
    links = _documented_links(question, evidence)
    if links:
        payload["documented_relationships"] = links
    prompt = ("Trả lời trực tiếp từng ý được hỏi bằng tiếng Việt có dấu, chỉ dùng tài liệu Python 3.12 được cấp. "
              "Dẫn ID cho từng nhận định, applies_to=['3.12']. Khi mục của một API nói rõ hành vi giống "
              "API khác, dẫn cả ID nêu quan hệ lẫn ID mô tả hành vi. Với scope=parameters, chỉ chuyển "
              "ý nghĩa tham số chung, giữ riêng đầu vào và giá trị trả về. parameter_definitions chứa "
              "nguyên văn định nghĩa, gồm cả điều kiện phát sinh lỗi nếu có. Nếu thiếu căn cứ trả insufficient_evidence.")
    draft = generate.validate_draft(client.complete(prompt, payload, generate.schema_for(evidence, ["3.12"]),
                                                    "generate").data, evidence, ["3.12"])
    if draft["status"] != "answer":
        return []
    claims = draft["claims"]
    # A single-API question can produce a valid parameter claim whose draft
    # cites only the definition. Give verification the reference and definition
    # together, while leaving the final citation decision to the verifier.
    requirements = {}
    for link in links:
        if (link["api"] != evidence[0]["section"] or not link.get("parameter_definitions")
                or re.search(r"\b" + re.escape(link["related_api"]) + r"\b", question, re.I)):
            continue
        primary_id, related_id = link["evidence_ids"]
        for claim in claims:
            if related_id in claim["evidence_ids"]:
                if primary_id not in claim["evidence_ids"]:
                    claim["evidence_ids"] = [primary_id, *claim["evidence_ids"]]
                requirements[claim["claim_id"]] = link["evidence_ids"]
    verification_payload = dict(payload, claims=claims)
    if requirements:
        verification_payload["required_citations_for_linked_claims"] = requirements
    response = client.complete("Kiểm chứng từng claim theo các ID đã dẫn và phạm vi trong scope_quote. "
                               "Khi scope=parameters, chỉ dùng mục được tham chiếu cho ý nghĩa tham số chung, "
                               "gồm điều kiện phát sinh lỗi được ghi trong định nghĩa tham số. Với mỗi nhận định "
                               "dựa trên tham chiếu, trả lại cả ID nêu quan hệ và ID mô tả hành vi. "
                               "Nếu có required_citations_for_linked_claims, chỉ đánh supported khi các ID đó "
                               "cùng chứng minh nhận định trong phạm vi tham số, và trả lại đủ các ID đó. "
                               "Khi tài liệu nói hai API có cùng hành vi, giữ các ngoại lệ của sự tương đương "
                               "được ghi rõ trong tài liệu. Chỉ đánh complete khi trả lời đủ câu hỏi.",
                               verification_payload, verify.SCHEMA, "verify")
    verdicts, coverage = verify.validate_verification(response.data, claims, evidence, {})
    if not coverage["complete"] or any(item["label"] != "supported" for item in verdicts):
        return []
    ids = {item["claim_id"]: item["evidence_ids"] for item in verdicts}
    for link in links:
        if link["api"] != evidence[0]["section"]:
            continue
        if link["scope"] == "parameters" and not re.search(
                r"\b" + re.escape(link["related_api"]) + r"\b", question, re.I):
            source_id, target_id = link["evidence_ids"]
            if any(target_id in cited and source_id not in cited for cited in ids.values()):
                return []
        for condition in link.get("documented_exceptions", []):
            exception = condition.split()[0]
            if exception in evidence[0]["text"]:
                continue
            for claim in claims:
                if (re.search(r"\b" + re.escape(exception) + r"\b", claim["text"])
                        and not set(link["evidence_ids"]) <= set(ids[claim["claim_id"]])):
                    return []
    return [dict(claim, evidence_ids=ids[claim["claim_id"]]) for claim in claims]
