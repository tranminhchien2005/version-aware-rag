"""Explicit retries from the application journal; reading history stays offline."""
import math
from contextlib import contextmanager
from pathlib import Path

from filelock import FileLock, Timeout

from ..generation import generate
from ..core.common import DataError, digest, empty_usage
from ..core.history import load_history
from ..core.pipeline import can_retry_generation
from ..core.version_policy import prepare, validate_chunk


def saved_context_complete(record):
    """Older or malformed records may be viewed but must not trigger requests."""
    try:
        pilot = isinstance(record.get("config"), dict) and record["config"].get("pilot_312") is True
        request = prepare(record["question"], record["requested_versions"], record["mode"], pilot=pilot)
        if request["status"] != "ready" or request["versions"] != record["requested_versions"]:
            return False
        if (not isinstance(record["config"], dict) or digest(record["config"]) != record["config_version"]
                or not isinstance(record["prompt_versions"], dict)
                or record["prompt_versions"]["generate"] != generate.prompt_version()
                or not isinstance(record["corpus_version"], str) or not record["corpus_version"]):
            return False
        if not isinstance(record["draft_claims"], list):
            return False
        usage = record["usage"]
        if (not isinstance(usage, dict) or type(usage["usage_complete"]) is not bool
                or any(type(usage[k]) is not int or usage[k] < 0 for k in empty_usage() if k != "usage_complete")):
            return False
        if (not isinstance(record["latency_ms"], (int, float)) or not math.isfinite(record["latency_ms"])
                or record["latency_ms"] < 0 or not isinstance(record["stage_ms"], dict)):
            return False
        evidence = record["evidence"]
        if not isinstance(evidence, list) or not evidence:
            return False
        for item in evidence:
            validate_chunk(item)
        ids = [item["chunk_id"] for item in evidence]
        if ids != record["retrieved_ids"] or len(set(ids)) != len(ids):
            return False
        calls = record["llm_calls"]
        if not isinstance(calls, list) or not calls or any(not isinstance(call, dict) for call in calls):
            return False
        first = calls[0]
        if (first.get("purpose") != "generate" or not isinstance(first.get("requested_model_id"), str)
                or not first["requested_model_id"] or first.get("payload") != generate.payload_for(
                    record["question"], record["requested_versions"], evidence)):
            return False
        if any(call.get("requested_model_id") != first["requested_model_id"] for call in calls):
            return False
        if record["status"] == "answer":
            claims = record["draft_claims"]
            raw = [{key: claim[key] for key in ("text", "applies_to", "evidence_ids")} for claim in claims]
            if generate.validate_draft({"status": "answer", "claims": raw}, evidence,
                                       record["requested_versions"])["claims"] != claims:
                return False
        error = record.get("error")
        return (error is None or (isinstance(error, dict) and isinstance(error.get("type"), str)
                                  and ("retryable" not in error or type(error["retryable"]) is bool)))
    except (KeyError, TypeError, ValueError, AttributeError, OverflowError):
        return False


def retry_options(entry):
    options = []
    attempts = {r["run_id"]: r for r in entry["attempts"]}
    for record in entry["records"]:
        if not saved_context_complete(record):
            continue
        if can_retry_generation(record):
            options.append({"kind": "generate", "record": record,
                            "verify_after": record["mode"] == "B" and entry["requested_mode"] in ("C", "ABC"),
                            "label": "Thử lại tạo câu trả lời " + record["mode"]})
        elif record["mode"] == "C" and record["status"] == "error":
            error = record["error"] or {}
            b = attempts.get(record.get("paired_b_run_id"))
            if (error.get("type") == "LLMError" and error.get("retryable")
                    and record["llm_calls"][-1].get("purpose") == "verify"
                    and b and b["status"] == "answer" and saved_context_complete(b)
                    and record["draft_claims"] == b["draft_claims"] and record["evidence"] == b["evidence"]):
                options.append({"kind": "verify", "record": record, "b": b,
                                "label": "Thử lại kiểm chứng C"})
        elif record["mode"] == "B" and record["status"] == "answer" and entry["pending_verification"]:
            options.append({"kind": "verify", "record": record, "b": record,
                            "label": "Tiếp tục kiểm chứng C"})
    return options


def _current_entry(path, run_id):
    for entry in load_history(path)["entries"]:
        if any(record["run_id"] == run_id for record in entry["records"]):
            return entry
    raise DataError("Lượt này không còn trong kết quả mới nhất. Hãy mở lại lịch sử.")


@contextmanager
def claim_retry(path, run_id):
    path = Path(path).resolve()
    entry_id = _current_entry(path, run_id)["id"]
    # A recovered B and its pending C belong to the same interaction.
    directory = path.parent / (path.name + ".retry-locks")
    directory.mkdir(exist_ok=True)
    lock = FileLock(directory / (digest(entry_id) + ".lock"))
    try:
        lock.acquire(timeout=0)
    except Timeout:
        raise DataError("Một phiên khác đang thử lại câu hỏi này. Hãy mở kết quả mới nhất trong lịch sử.") from None
    try:
        # The previous owner may have finished between the first read and acquisition.
        yield _current_entry(path, run_id)
    finally:
        lock.release()


def retry_saved_result(path, run_id, pipeline_factory=None):
    with claim_retry(path, run_id) as entry:
        return _retry_from_entry(path, entry, run_id, pipeline_factory)


def _retry_from_entry(path, entry, run_id, pipeline_factory):
    option = next((option for option in retry_options(entry) if option["record"]["run_id"] == run_id), None)
    if option is None:
        raise DataError("Lượt này không còn lỗi có thể thử lại hoặc thiếu dữ liệu. Mở kết quả mới nhất, hoặc đưa câu hỏi vào biểu mẫu.")
    if pipeline_factory is None:
        from ..core.runtime import make_pipeline
        pipeline_factory = make_pipeline
    kwargs = {}
    if option["record"].get("config", {}).get("pilot_312"):
        from ..core.common import corpus_root
        kwargs["root"] = corpus_root(option["record"]["config"])
    pipeline = pipeline_factory(log_path=path, **kwargs)
    try:
        if option["kind"] == "generate":
            retried = pipeline.retry_generation(option["record"])
            results = [retried]
            if (retried.get("error") or {}).get("type") == "LogError":
                raise DataError("Không lưu được lượt thử lại. Kiểm tra quyền ghi và dung lượng.")
            if option["verify_after"]:
                results.append(pipeline.verify_b(retried))
        else:
            b = option["b"]
            pipeline.check_retry_context(b)
            previous_c = option["record"] if option["record"]["mode"] == "C" else None
            results = [pipeline.verify_b(b, previous_c=previous_c)]
        if any((r.get("error") or {}).get("type") == "LogError" for r in results):
            raise DataError("Không lưu được lượt thử lại. Kiểm tra quyền ghi và dung lượng.")
        return results
    finally:
        pipeline.close()
