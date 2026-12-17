"""One orchestration path; C is a transformation of the exact B record."""
from __future__ import annotations

import copy
import time
import uuid

from ..generation import generate
from ..verification import verify
from ..verification.affix_comparison import affix_no_match_completions
from ..compatibility.api_lifecycle import DOCUMENTATION_MODE, lifecycle_answer
from ..generation.citation_continuation import complete_citations
from .common import VERSIONS, DataError, add_usage, append_jsonl, digest, empty_usage, redact, utc_now
from ..generation.literal_examples import fill_direct_isqrt, fill_sqrt_check
from ..generation.llm_client import LLMError
from ..retrieval.query_terms import QUERY_EXPANSION_CONFIG
from .version_policy import prepare
from ..generation.worked_examples import exp2_comparison_claims, fill_direct_exp2, trunc_choice_completions

MESSAGES = {"insufficient_evidence": "Chưa đủ bằng chứng trong kho để xác nhận câu trả lời.",
            "error": "Không hoàn thành được yêu cầu do lỗi dữ liệu hoặc dịch vụ."}


def can_retry_generation(record):
    error = record.get("error") or {}
    calls = record.get("llm_calls") or []
    return (record.get("mode") in ("A", "B") and record.get("status") == "error"
            and isinstance(error, dict) and error.get("type") == "LLMError" and bool(error.get("retryable"))
            and bool(record.get("evidence")) and isinstance(calls, list) and bool(calls)
            and isinstance(calls[-1], dict) and calls[-1].get("purpose") == "generate")


class Pipeline:
    def __init__(self, retriever, client, config, log_path=None, interaction_id=None, *, generation_system=None):
        self._retriever, self._client = retriever, client
        self.config, self.log_path = config, log_path
        self.interaction_id = interaction_id
        self._generation_system = generation_system

    def _get_retriever(self):
        if callable(self._retriever):
            self._retriever = self._retriever()
        return self._retriever

    def _get_client(self):
        if callable(self._client):
            self._client = self._client()
        return self._client

    def close(self):
        if not callable(self._client) and hasattr(self._client, "close"):
            self._client.close()

    def _new(self, question, versions, mode, question_id):
        record = {"run_id": uuid.uuid4().hex, "created_at": utc_now(), "question_id": question_id,
                "question": question, "requested_versions": versions, "mode": mode,
                "status": "error", "answer": "", "claims": [], "citations": [],
                "retrieved_ids": [], "evidence": [], "draft_claims": [], "verification": [],
                "latency_ms": 0, "stage_ms": {}, "usage": empty_usage(), "llm_calls": [],
                "config": copy.deepcopy(self.config), "config_version": digest(self.config),
                "prompt_versions": {"generate": generate.prompt_version(self._generation_system),
                                    "verify": verify.prompt_version()},
                "corpus_version": None, "error": None, "synthetic": False}
        if self.interaction_id is not None:
            record["interaction_id"] = self.interaction_id
        return record

    def _call(self, record, purpose, system, payload, schema):
        started = time.perf_counter()
        call = {"purpose": purpose, "system": system, "payload": payload, "schema_sha256": digest(schema)}
        try:
            client = self._get_client()
            call["requested_model_id"] = getattr(client, "model_id", None)
            reply = client.complete(system, payload, schema, purpose)
            call.update(model_id=reply.model_id, response=reply.data, usage=reply.usage)
            record["usage"] = add_usage(record["usage"], reply.usage)
            return reply.data
        except LLMError as exc:
            call.update(error=str(exc), usage=exc.usage)
            record["usage"] = add_usage(record["usage"], exc.usage)
            raise
        finally:
            call["latency_ms"] = (time.perf_counter() - started) * 1000
            record["stage_ms"][purpose] = record["stage_ms"].get(purpose, 0) + call["latency_ms"]
            record["llm_calls"].append(call)

    def _set_answer(self, record, claims):
        record["claims"] = copy.deepcopy(claims)
        record["answer"] = generate.render_answer(claims)
        record["citations"] = generate.citations_for(claims, record["evidence"])
        record["status"] = "answer"

    def _set_insufficient_evidence(self, record):
        # Keep the draft and evidence for tracing, but publish no unchecked claims.
        record.update(status="insufficient_evidence", claims=[], citations=[],
                      answer=MESSAGES["insufficient_evidence"])

    def _generate(self, record):
        question, versions, evidence = (record[key] for key in ("question", "requested_versions", "evidence"))
        system = generate.SYSTEM if self._generation_system is None else self._generation_system
        payload = generate.payload_for(question, versions, evidence)
        schema = generate.schema_for(evidence, versions)
        data = self._call(record, "generate", system, payload, schema)
        draft = generate.validate_draft(data, evidence, versions)
        if self._generation_system is None and (flagged := generate.claims_to_localize(question, draft["claims"])):
            repair_payload = dict(payload, draft_claims=draft["claims"], claims_to_localize=flagged)
            repaired = self._call(record, "generate", system + "\n\n" + generate.LOCALIZE, repair_payload, schema)
            localized = generate.validate_draft(repaired, evidence, versions)
            generate.validate_localization(draft, localized, flagged)
            draft = localized
        comparison = exp2_comparison_claims(question, versions, evidence) if self._generation_system is None else None
        if comparison is not None:
            if comparison and comparison != draft["claims"]:
                record["draft_completions"] = [claim["claim_id"] for claim in comparison]
            draft = {"status": "answer" if comparison else "insufficient_evidence", "claims": comparison}
        elif self._generation_system is None and draft["status"] == "insufficient_evidence":
            claim = (fill_direct_exp2(question, versions, evidence)
                     or fill_direct_isqrt(question, versions, evidence)
                     or fill_sqrt_check(question, versions, evidence))
            if claim:
                draft = {"status": "answer", "claims": [claim]}
                record["draft_completions"] = [claim["claim_id"]]
        elif self._generation_system is None and len(draft["claims"]) < 30:
            completions = trunc_choice_completions(question, versions, draft["claims"], evidence)
            completions = completions[:1] + affix_no_match_completions(question, versions, draft["claims"], evidence)
            for completion in completions[:30 - len(draft["claims"])]:
                claim = {"claim_id": f"c{len(draft['claims']) + 1}", **completion}
                draft["claims"].append(claim)
                record.setdefault("draft_completions", []).append(claim["claim_id"])
        additions = complete_citations(draft["claims"], evidence, question=question, versions=versions)
        if additions:
            record["citation_completions"] = additions
        record["draft_claims"] = copy.deepcopy(draft["claims"])
        if draft["status"] == "answer":
            self._set_answer(record, draft["claims"])
        else:
            self._set_insufficient_evidence(record)

    def _error(self, record, exc):
        record.update(status="error", claims=[], citations=[], answer=MESSAGES["error"],
                      error={"type": type(exc).__name__, "message": str(exc)})
        if isinstance(exc, LLMError):
            record["error"].update(code=exc.code, retryable=exc.retryable)

    def _save(self, record):
        safe = redact(record)
        if self.log_path:
            try:
                append_jsonl(self.log_path, safe)
            except OSError:
                safe.update(status="error", claims=[], citations=[], answer="Không ghi được nhật ký; kiểm tra quyền ghi và dung lượng.",
                            error={"type": "LogError", "message": "Không lưu được JSONL"})
        return safe

    def _draft(self, question, versions, mode, question_id, requested_mode=None):
        record = self._new(question, versions, mode, question_id)
        if requested_mode is not None:
            record["requested_mode"] = requested_mode
        started = time.perf_counter()
        try:
            request = prepare(question, versions, mode, pilot=self.config.get("pilot_312", False))
            record["requested_versions"] = request["versions"]
            if request["status"] != "ready":
                record.update(status=request["status"], answer=request["message"])
                return record
            load_started = time.perf_counter()
            retriever = self._get_retriever()
            record["stage_ms"]["load_index"] = (time.perf_counter() - load_started) * 1000
            record["corpus_version"] = retriever.corpus_version
            search_started = time.perf_counter()
            evidence = retriever.search(question, request["versions"], mode)
            if self.config.get("pilot_312") and mode != "A":
                if any(c["source_version"] not in request["versions"] for c in evidence):
                    raise DataError("Đoạn truy xuất nằm ngoài phiên bản đã chọn.")
                if not all(any(c["source_version"] == v for c in evidence) for v in request["versions"]):
                    evidence = []
            record["stage_ms"]["retrieve"] = (time.perf_counter() - search_started) * 1000
            record["evidence"] = evidence
            record["retrieved_ids"] = [e["chunk_id"] for e in evidence]
            if not evidence:
                self._set_insufficient_evidence(record)
                if self.config.get("pilot_312"):
                    record["answer"] = ("Kho thử nghiệm chưa có đủ đoạn phù hợp cho các phiên bản được hỏi. "
                                        "Chưa thể kết luận API có tồn tại trong từng phiên bản hay không.")
                return record
            self._generate(record)
        except Exception as exc:
            self._error(record, exc)
        finally:
            record["latency_ms"] = (time.perf_counter() - started) * 1000
        return record

    def retry_generation(self, previous):
        """Retry a temporary A/B service failure on its saved evidence only."""
        if not can_retry_generation(previous):
            raise DataError("Chỉ thử lại lỗi dịch vụ tạm thời ở bước tạo câu trả lời A/B")
        self.check_retry_context(previous)
        record = self._new(previous["question"], copy.deepcopy(previous["requested_versions"]),
                           previous["mode"], previous.get("question_id"))
        for field in ("corpus_version", "evidence", "retrieved_ids"):
            record[field] = copy.deepcopy(previous[field])
        if "config" in previous:
            record.update(config=copy.deepcopy(previous["config"]), config_version=previous["config_version"])
        for field in ("interaction_id", "requested_mode"):
            if field in previous:
                record[field] = previous[field]
        record.update(generation_retry_of=previous["run_id"],
                      generation_attempt=previous.get("generation_attempt", 1) + 1)
        started = time.perf_counter()
        try:
            self._generate(record)
        except Exception as exc:
            self._error(record, exc)
        record["generation_ms"] = (time.perf_counter() - started) * 1000
        record["latency_ms"] = previous["latency_ms"] + record["generation_ms"]
        record["incremental_usage"] = copy.deepcopy(record["usage"])
        record["usage"] = add_usage(previous["usage"], record["usage"])
        record["llm_calls"] = copy.deepcopy(previous["llm_calls"]) + record["llm_calls"]
        return self._save(record)

    def _matches_saved_context_config(self, record):
        version = record.get("config_version")
        if version == digest(self.config):
            return True
        saved = record.get("config")
        if not isinstance(saved, dict) or version != digest(saved):
            return False
        # Reusing saved evidence does not run query expansion again.
        return ({k: v for k, v in saved.items() if k != QUERY_EXPANSION_CONFIG}
                == {k: v for k, v in self.config.items() if k != QUERY_EXPANSION_CONFIG})

    def check_retry_context(self, record):
        """Check compatibility before sending a saved context to a service."""
        if (not self._matches_saved_context_config(record)
                or record.get("prompt_versions", {}).get("generate") != generate.prompt_version(self._generation_system)):
            raise DataError("Cấu hình hoặc prompt đã đổi; cần gửi lại câu hỏi")
        client = self._get_client()
        requested_model = record["llm_calls"][0].get("requested_model_id")
        if requested_model and requested_model != getattr(client, "model_id", None):
            raise DataError("Model đã đổi; cần gửi lại câu hỏi với cấu hình hiện tại")

    def verify_b(self, b_record, previous_c=None, *, verifier=verify):
        """No new retrieval or generation here. B is never mutated."""
        if b_record.get("mode") != "B" or not self._matches_saved_context_config(b_record):
            raise DataError("C phải nhận kết quả B cùng cấu hình")
        if previous_c is not None:
            if (b_record["status"] != "answer" or previous_c.get("mode") != "C"
                    or previous_c.get("status") != "error" or not (previous_c.get("error") or {}).get("retryable")
                    or previous_c.get("paired_b_run_id") != b_record["run_id"]
                    or previous_c.get("config_version") != b_record["config_version"]
                    or previous_c.get("draft_claims") != b_record["draft_claims"]
                    or previous_c.get("evidence") != b_record["evidence"]):
                raise DataError("Chỉ thử lại lỗi dịch vụ của C trên đúng bản B đã lưu")
            self.check_retry_context(b_record)
        c_record = copy.deepcopy(b_record)
        c_record.update(
            run_id=uuid.uuid4().hex, created_at=utc_now(), mode="C", paired_b_run_id=b_record["run_id"],
            b_draft_sha256=digest({"claims": b_record["draft_claims"], "evidence": b_record["evidence"]}))
        c_record["prompt_versions"]["verify"] = verifier.prompt_version()
        started = time.perf_counter()
        try:
            if b_record["status"] == "answer":
                draft_issues = verifier.rule_check(b_record["draft_claims"], b_record["evidence"])
                early_coverage_gap = verifier.recursion_coverage(b_record["question"], b_record["requested_versions"],
                                                         b_record["draft_claims"], b_record["evidence"])
                pairwise_check = getattr(verifier, "pairwise_coverage", None)
                if pairwise_check and not early_coverage_gap:
                    early_coverage_gap = pairwise_check(b_record["question"], b_record["requested_versions"],
                                                   b_record["draft_claims"], b_record["evidence"])
                bisect_check = getattr(verifier, "bisect_position_check", None)
                for check_name in ("api_purpose_gap", "chainmap_read_gap", "trunc_choice_gap", "affix_direction_gap", "affix_no_match_gap"):
                    check = getattr(verifier, check_name, None)
                    if check and not early_coverage_gap:
                        early_coverage_gap = check(b_record["question"], b_record["requested_versions"],
                                                   b_record["draft_claims"], b_record["evidence"])
                bisect_result = None
                if bisect_check and not draft_issues and not early_coverage_gap:
                    bisect_result = bisect_check(b_record["question"], b_record["requested_versions"],
                                                 b_record["draft_claims"], b_record["evidence"])
                if early_coverage_gap:
                    # A known missing requirement is enough to refuse the draft.
                    # No semantic verdicts are fabricated for unexamined claims.
                    verdicts, coverage = [], early_coverage_gap
                elif bisect_result:
                    verdicts, coverage = bisect_result
                else:
                    units, parents = verifier.proposition_units(b_record["draft_claims"])
                    c_record["verification_units"] = copy.deepcopy(units)
                    unit_rules = verifier.rule_check(units, b_record["evidence"])
                    scenario_check = getattr(verifier, "scenario_issues", None)
                    if scenario_check:
                        unit_rules.update(scenario_check(b_record["question"], units, b_record["evidence"]))
                    question, versions, evidence = (b_record[key] for key in ("question", "requested_versions", "evidence"))
                    if verifier is verify:
                        payload = generate.payload_for(question, versions, evidence)
                    else:
                        payload = {"question": question, "requested_versions": versions,
                                   "evidence": generate.evidence_for_prompt(evidence)}
                    payload["claims"] = units
                    data = self._call(c_record, "verify", verifier.SYSTEM, payload, verifier.SCHEMA)
                    unit_verdicts, coverage = verifier.validate_verification(data, units, b_record["evidence"], unit_rules)
                    verdicts = verifier.aggregate_propositions(b_record["draft_claims"], units, parents, unit_verdicts)
                    counter = payload.get("worked_examples", {}).get("collections.Counter")
                    if counter:
                        verifier.check_counter_citations(b_record["draft_claims"], verdicts, counter)
                c_record.update(verification=verdicts, question_coverage=coverage)
                coverage_gap = verifier.current_behavior_coverage(b_record["question"], b_record["requested_versions"],
                                                                 b_record["draft_claims"])
                scope_check = getattr(verifier, "iso_answer_scope_gap", None)
                if not coverage_gap and not early_coverage_gap and scope_check is not None:
                    coverage_gap = scope_check(b_record["question"], b_record["requested_versions"],
                                               b_record["draft_claims"], b_record["evidence"])
                if coverage_gap and not early_coverage_gap:
                    c_record["semantic_question_coverage"] = copy.deepcopy(coverage)
                    coverage = coverage_gap
                    c_record["question_coverage"] = coverage
                covered = {version for claim in b_record["draft_claims"] for version in claim["applies_to"]}
                missing = sorted(set(b_record["requested_versions"]) - covered)
                if missing:
                    c_record["missing_versions"] = missing
                    coverage = dict(complete=False, rule_override=True,
                                    reason="Bản nháp thiếu nhận định cho Python " + ", ".join(missing) + ".")
                    c_record["question_coverage"] = coverage
                if early_coverage_gap:
                    coverage = dict(early_coverage_gap)
                    if missing:
                        coverage["reason"] = c_record["question_coverage"]["reason"] + " " + coverage["reason"]
                    c_record["question_coverage"] = coverage
                if not coverage["complete"] or any(verdict["label"] != "supported" for verdict in verdicts):
                    self._set_insufficient_evidence(c_record)
                    if not coverage["complete"]:
                        c_record["answer"] += " " + coverage["reason"]
        except Exception as exc:
            self._error(c_record, exc)
        c_record["verification_ms"] = (time.perf_counter() - started) * 1000
        c_record["latency_ms"] = b_record["latency_ms"] + c_record["verification_ms"]
        c_record["incremental_usage"] = {
            usage_field: c_record["usage"][usage_field] - b_record["usage"][usage_field]
            for usage_field in empty_usage() if usage_field != "usage_complete"
        }
        c_record["incremental_usage"]["usage_complete"] = all(
            call.get("usage", {}).get("usage_complete", True)
            for call in c_record["llm_calls"] if call["purpose"] == "verify")
        if previous_c is not None:
            c_record["verification_retry_of"] = previous_c["run_id"]
            c_record["verification_attempt"] = previous_c.get("verification_attempt", 1) + 1
            c_record["usage"] = add_usage(previous_c["usage"], c_record["incremental_usage"])
            c_record["latency_ms"] = previous_c["latency_ms"] + c_record["verification_ms"]
        return self._save(c_record)

    def run_verified(self, question, requested_versions, question_id=None):
        """Persist the requested C mode before verification can be interrupted."""
        b_record = self._save(self._draft(question, requested_versions, "B", question_id, requested_mode="C"))
        return b_record, self.verify_b(b_record)

    def run(self, question, requested_versions, mode="B", question_id=None):
        if mode == "C":
            return self.run_verified(question, requested_versions, question_id)[1]
        return self._save(self._draft(question, requested_versions, mode, question_id))

    def run_documentation(self, question, requested_versions, intent, get_index):
        """Save a document-backed answer through the interactive history path."""
        record = self._new(question, requested_versions, DOCUMENTATION_MODE, None)
        started = time.perf_counter()
        try:
            request = prepare(question, requested_versions or list(VERSIONS), "B")
            record["requested_versions"] = request["versions"]
            if request["status"] != "ready":
                record.update(status=request["status"], answer=request["message"])
            elif VERSIONS[-1] not in request["versions"]:
                record.update(status="clarify", answer=f"Chọn so sánh {' và '.join(VERSIONS)} để tra mốc thay đổi.")
            else:
                index = get_index()
                record["corpus_version"] = index.meta["corpus_version"]
                if index.symbol_map_version:
                    record["corpus_version"] = digest({"base_corpus_version": record["corpus_version"],
                                                       "symbol_map_version": index.symbol_map_version})
                record.update(lifecycle_answer(intent, index))
                record["citations"] = generate.citations_for(record["claims"], record["evidence"])
        except Exception as exc:
            self._error(record, exc)
        finally:
            record["latency_ms"] = (time.perf_counter() - started) * 1000
        return self._save(record)

    def run_paired(self, question, requested_versions, question_id=None, order="AB"):
        records = {}
        for mode in order:
            records[mode] = self._save(self._draft(question, requested_versions, mode, question_id, requested_mode="ABC"))
        records["C"] = self.verify_b(records["B"])
        return [records[mode] for mode in "ABC"]
