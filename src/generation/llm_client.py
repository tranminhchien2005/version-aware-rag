"""Provider boundary: real Gemini client, with bounded attempts and safe errors."""
from __future__ import annotations

import json
import hashlib
import math
import os
import re
import random
import time
import threading
from dataclasses import dataclass
from email.utils import parsedate_to_datetime

from ..core.common import DataError, empty_usage, redact


@dataclass
class LLMReply:
    data: dict
    usage: dict
    model_id: str


class LLMError(RuntimeError):
    def __init__(self, message, usage=None, *, code=None, retryable=False):
        super().__init__(message)
        self.usage = usage or empty_usage()
        self.code = code
        self.retryable = retryable


class RequestPacer:
    """Share request start times across clients using the same key and model."""

    def __init__(self):
        self.lock = threading.Lock()
        self.next_request_at = 0.0

    def wait(self, interval, deadline=None):
        while True:
            remaining = deadline - time.monotonic() if deadline is not None else None
            if remaining is not None and remaining <= 0:
                raise TimeoutError("Hết thời gian chờ lịch gọi Gemini")
            if not self.lock.acquire(timeout=remaining if remaining is not None else -1):
                raise TimeoutError("Hết thời gian chờ lịch gọi Gemini")
            try:
                now = time.monotonic()
                delay = self.next_request_at - now
                if delay <= 0:
                    self.next_request_at = now + interval
                    return
            finally:
                self.lock.release()
            time.sleep(min(delay, remaining if remaining is not None else 60, 60))

    def defer(self, seconds):
        with self.lock:
            self.next_request_at = max(self.next_request_at, time.monotonic() + seconds)


_pacers = {}
_pacers_lock = threading.Lock()


def request_pacer(api_key, model_id):
    identity = (hashlib.sha256(api_key.encode("utf-8")).hexdigest(), model_id)
    with _pacers_lock:
        return _pacers.setdefault(identity, RequestPacer())


def retry_delay(error, attempt):
    """Use exponential backoff with jitter and respect provider wait hints."""
    code = getattr(error, "code", None)
    delay = min(10 * 2 ** attempt, 60) if code in (500, 502, 503, 504) else min(2 ** attempt, 4)
    if code != 503:
        delay += random.uniform(0, 1)
    response = getattr(error, "response", None)
    headers = getattr(response, "headers", None) or {}
    header = headers.get("retry-after") or headers.get("Retry-After")
    hints = []
    if header:
        try:
            hints.append(float(header))
        except (ValueError, TypeError):
            try:
                hints.append(parsedate_to_datetime(header).timestamp() - time.time())
            except (TypeError, ValueError, OSError, OverflowError):
                pass
    payload = getattr(error, "details", None)
    if isinstance(payload, dict):
        payload = payload.get("error", payload)
    details = payload.get("details") if isinstance(payload, dict) else None
    for item in details if isinstance(details, list) else ():
        if isinstance(item, dict) and item.get("@type") == "type.googleapis.com/google.rpc.RetryInfo":
            match = re.fullmatch(r"(\d+(?:\.\d+)?)s", str(item.get("retryDelay", "")))
            if match:
                hints.append(float(match[1]))
    message = getattr(error, "message", None)
    if isinstance(message, str):
        match = re.search(r"\bretry in\s+(?=\d)(?:(\d+)h)?(?:(\d+)m)?(?:(\d+(?:\.\d+)?)s)?(?!\w)",
                          message, re.IGNORECASE)
        if match:
            hours, minutes, seconds = match.groups()
            hints.append(float(hours or 0) * 3600 + float(minutes or 0) * 60 + float(seconds or 0))
    for seconds in hints:
        if math.isfinite(seconds):
            delay = max(delay, seconds)
    if code == 429 and not any(math.isfinite(seconds) and seconds > 0 for seconds in hints):
        delay = 60
    if code == 503:
        # Spread retries even when many clients receive the same Retry-After.
        delay += random.uniform(0, min(delay / 4, 10))
    return delay


class GeminiClient:
    """Uses documented google-genai models.generate_content, not guessed SDK APIs."""

    def __init__(self, config):
        self.model_id = os.environ.get("LLM_MODEL", "").strip()
        api_key = os.environ.get("GEMINI_API_KEY", "").strip()
        if not api_key or not self.model_id:
            raise DataError("Cần cấu hình GEMINI_API_KEY và LLM_MODEL trong Streamlit Secrets hoặc .env trên máy.")
        try:
            from google import genai
            from google.genai import types
        except ImportError as exc:
            raise DataError("Chưa cài google-genai. Chạy pip install -r requirements.txt trong Python 3.11+.") from exc
        try:
            timeout = float(os.environ.get("LLM_TIMEOUT_SECONDS", "60"))
            self.attempts = int(os.environ.get("LLM_MAX_ATTEMPTS", "4"))
            self.min_interval = float(os.environ.get("LLM_MIN_INTERVAL_SECONDS", "5"))
            self.total_timeout = float(os.environ.get("LLM_TOTAL_TIMEOUT_SECONDS", "180"))
        except ValueError:
            raise DataError("Timeout, khoảng cách gọi và số lần gọi phải là số hợp lệ") from None
        if (not 1 <= self.attempts <= 4 or not 1 <= timeout <= 300
                or not 0 <= self.min_interval <= 60 or not 1 <= self.total_timeout <= 600):
            raise DataError("Timeout phải 1..300 giây; tổng thời gian 1..600 giây; số lần gọi 1..4; khoảng cách gọi 0..60 giây")
        self.timeout = timeout
        self.pacer = request_pacer(api_key, self.model_id)
        self.types = types
        self.config = config
        self.client = genai.Client(api_key=api_key, http_options=types.HttpOptions(
            timeout=int(timeout * 1000), retry_options=types.HttpRetryOptions(attempts=1)))

    def close(self):
        self.client.close()

    def complete(self, system, payload, schema, purpose):
        usage = empty_usage()
        deadline = time.monotonic() + self.total_timeout
        generation_options = dict(system_instruction=system, response_mime_type="application/json",
                       response_json_schema=schema, max_output_tokens=self.config["llm_max_output_tokens"],
                       automatic_continuation=False)
        if self.config.get("llm_temperature") is not None:
            generation_options["temperature"] = self.config["llm_temperature"]
        for attempt in range(self.attempts):
            try:
                self.pacer.wait(self.min_interval, deadline)
            except TimeoutError:
                raise LLMError("Đã hết thời gian chờ Gemini; hãy thử lại sau.", usage, retryable=True) from None
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise LLMError("Đã hết thời gian xử lý Gemini; hãy thử lại sau.", usage, retryable=True)
            generation_options["http_options"] = self.types.HttpOptions(timeout=max(1, int(min(self.timeout, remaining) * 1000)))
            usage["calls"] += 1
            try:
                response = self.client.models.generate_content(
                    model=self.model_id, contents=json.dumps(payload, ensure_ascii=False),
                    config=self.types.GenerateContentConfig(**generation_options))
            except Exception as exc:
                usage["usage_complete"] = False
                code = getattr(exc, "code", None)
                retryable = (code in (429, 500, 502, 503, 504) or isinstance(exc, (TimeoutError, ConnectionError))
                             or any(base.__name__ in ("TransportError", "TimeoutException") for base in type(exc).__mro__))
                delay = retry_delay(exc, attempt) if retryable else None
                if delay is not None:
                    self.pacer.defer(delay)
                    if attempt + 1 < self.attempts and delay < deadline - time.monotonic():
                        continue
                # Expose only the provider's message field, redacted and bounded;
                # never stringify request objects, headers or the full exception.
                detail = redact(getattr(exc, "message", ""))
                detail = detail[:800] if isinstance(detail, str) else ""
                raise LLMError("Lỗi dịch vụ LLM ({}, mã {}). {}".format(type(exc).__name__, code,
                               detail or "Kiểm tra mạng, khóa, model ID và hạn mức."), usage,
                               code=code, retryable=retryable) from None
            usage_metadata = getattr(response, "usage_metadata", None)
            if usage_metadata is None:
                usage["usage_complete"] = False
            else:
                for usage_field, provider_field in (("input_tokens", "prompt_token_count"),
                                       ("output_tokens", "candidates_token_count"),
                                       ("thought_tokens", "thoughts_token_count"), ("total_tokens", "total_token_count")):
                    usage[usage_field] += getattr(usage_metadata, provider_field, 0) or 0
            try:
                response_text = getattr(response, "text", None)
            except (ValueError, TypeError):
                raise LLMError("Không đọc được nội dung trả về của LLM.", usage) from None
            if not response_text or not response_text.strip():
                raise LLMError("LLM trả nội dung rỗng hoặc bị chặn.", usage)
            try:
                data = json.loads(response_text)
            except (TypeError, json.JSONDecodeError):
                raise LLMError("LLM trả JSON không hợp lệ.", usage) from None
            if not isinstance(data, dict):
                raise LLMError("Đầu ra LLM phải là JSON object.", usage)
            return LLMReply(data, usage, getattr(response, "model_version", None) or self.model_id)
        raise LLMError("Không nhận được phản hồi LLM.", usage)
