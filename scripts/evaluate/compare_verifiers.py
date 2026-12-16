"""Compare a trusted local Git verifier and the working-tree verifier on saved B drafts."""
import argparse
from collections import Counter
from contextlib import contextmanager
from importlib import import_module
from io import BytesIO
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from types import ModuleType
from zipfile import ZipFile

from scripts.evaluate.cli import read_snapshot
from scripts.evaluate.recheck_verifier import load_pairs
from scripts.evaluate.verifier_cases import archived_sources, load_archived_cases, load_cases, read_suite
from src.verification import verify
from src.core.common import ROOT, DataError, digest, empty_usage, file_hash, load_environment, read_jsonl, write_json
from src.core.evaluation import ratio, validate_score, verification_outcomes
from src.generation.llm_client import GeminiClient
from src.core.pipeline import Pipeline


def _git(*args):
    try:
        return subprocess.check_output(["git", *args], cwd=ROOT, stderr=subprocess.PIPE)
    except subprocess.CalledProcessError as error:
        raise DataError("Git: " + error.stderr.decode("utf-8", errors="replace").strip()) from error


@contextmanager
def baseline_verifier(ref):
    commit = _git("rev-parse", "--verify", "--end-of-options", ref + "^{commit}").decode("ascii").strip()
    with TemporaryDirectory(prefix="rag-verifier-") as temporary, ZipFile(
            BytesIO(_git("archive", "--format=zip", commit, "src"))) as archive:
        folder = Path(temporary)
        for name in archive.namelist():
            path = Path(name)
            if path.parts[0] == "src" and path.suffix == ".py":
                target = folder / path.relative_to("src")
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(archive.read(name))
        package = ModuleType("_rag_baseline_verifier")
        package.__path__ = [str(folder)]
        sys.modules[package.__name__] = package
        try:
            try:
                suffix = ".verification.verify" if (folder / "verification/verify.py").exists() else ".verify"
                module = import_module(package.__name__ + suffix)
                for member in ("prompt_version", "rule_check", "recursion_coverage", "proposition_units",
                               "validate_verification", "aggregate_propositions", "current_behavior_coverage",
                               "SYSTEM", "SCHEMA"):
                    getattr(module, member)
            except (ImportError, AttributeError) as error:
                raise DataError("Mốc Git không tương thích với giao diện kiểm chứng hiện tại") from error
            yield module, {"commit": commit, "verifier_prompt": module.prompt_version(),
                           "source_files": source_hashes(folder)}
        finally:
            for name in list(sys.modules):
                if name == package.__name__ or name.startswith(package.__name__ + "."):
                    del sys.modules[name]


def source_hashes(folder):
    return {path.relative_to(folder).as_posix(): file_hash(path) for path in sorted(folder.rglob("*.py"))}


def draft_digest(b):
    return digest({"claims": b["draft_claims"], "evidence": b["evidence"]})


def case_identity(b):
    return {"question_id": b["question_id"], "repetition": b["repetition"], "b_run_id": b["run_id"],
            "requested_versions": b["requested_versions"], "b_status": b["status"],
            "b_draft_sha256": draft_digest(b), "b_record_sha256": digest(b)}


def read_draft_scores(path, drafts):
    if path is None:
        return {}
    by_id = {b["run_id"]: b for b in drafts}
    scores = {}
    for row in read_jsonl(path):
        run_id = row.get("run_id")
        if row.get("mode") not in (None, "B") and run_id not in by_id:
            continue
        b = by_id.get(run_id)
        if (b is None or run_id in scores or row.get("mode", "B") != "B"
                or row.get("question_id", b["question_id"]) != b["question_id"]
                or row.get("system_status", b["status"]) != b["status"]):
            raise DataError("Phiếu chấm B trùng hoặc không khớp log: " + str(run_id))
        scores[run_id] = row if validate_score(row, b) else {}
    return {key: value for key, value in scores.items() if value}


def result_row(b, c, verifier):
    if (c["mode"] != "C" or c["paired_b_run_id"] != b["run_id"]
            or c["question"] != b["question"] or c["requested_versions"] != b["requested_versions"]
            or c["b_draft_sha256"] != draft_digest(b) or c["draft_claims"] != b["draft_claims"]
            or c["evidence"] != b["evidence"] or c["prompt_versions"]["verify"] != verifier.prompt_version()
            or (c["status"] == "answer" and (c["claims"] != b["claims"] or c["citations"] != b["citations"]))):
        raise DataError("Kết quả C không khớp bản B đã khóa: " + b["run_id"])
    return {"run_id": c["run_id"], "status": c["status"], "error": c["error"],
            "question_coverage": c.get("question_coverage"), "verdicts": c["verification"],
            "verification_units": len(c.get("verification_units", [])),
            "verification_ms": c["verification_ms"], "incremental_usage": c["incremental_usage"],
            "response_models": [call.get("model_id") for call in c["llm_calls"][len(b["llm_calls"]):]]}


def metrics(drafts, results, scores):
    outcomes = verification_outcomes(drafts + results, scores)
    reviewed_publications = [scores[c["paired_b_run_id"]] for c in results
                             if c["status"] == "answer" and c["paired_b_run_id"] in scores]
    usage = empty_usage()
    for c in results:
        for field in usage:
            if field != "usage_complete":
                usage[field] += c["incremental_usage"][field]
        usage["usage_complete"] &= c["incremental_usage"]["usage_complete"]
    return {"statuses": dict(Counter(c["status"] for c in results)),
            "verifier_api_errors": sum((c["error"] or {}).get("type") == "LLMError"
                                       and any(call["purpose"] == "verify" for call in c["llm_calls"]) for c in results),
            "reviewed_b_outcomes": outcomes,
            "incorrect_blocked": ratio(outcomes["incorrect"]["insufficient_evidence"], sum(outcomes["incorrect"].values())),
            "correct_refused": ratio(outcomes["correct"]["insufficient_evidence"], sum(outcomes["correct"].values())),
            "published_b_citation_support": {
                **ratio(sum(score["claims_supported"] for score in reviewed_publications),
                        sum(score["claims_total"] for score in reviewed_publications)),
                "reviewed_answers": len(reviewed_publications),
                "unreviewed_answers": outcomes["pending_review"]["answer"]},
            "incremental_usage": usage}


def write_table(path, rows):
    lines = [
        "# So sánh hai bộ kiểm chứng",
        "",
        "| Câu hỏi | Lần lặp | Điểm B hoặc kỳ vọng C | C cũ | C mới | Lần gọi cũ / mới |",
        "|---|---:|---|---|---|---:|",
    ]
    for row in rows:
        question_id = row["question_id"].replace("|", "\\|").replace("\n", " ").replace("\r", " ")
        review = row.get("b_review")
        if review is not None:
            grade = "Đúng" if review["answer_correct"] else "Sai"
        else:
            grade = row.get("control", {}).get("expected_c_status", "Chờ chấm")
        old, new = row["baseline"], row["candidate"]
        lines.append(f"| {question_id} | {row['repetition']} | {grade} | {old['status']} | {new['status']} | "
                     f"{old['incremental_usage']['calls']} / {new['incremental_usage']['calls']} |")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def compare(args):
    cases_path = getattr(args, "cases", None)
    paths = {"cases": cases_path} if cases_path else {
        name: args.frozen / name for name in ("freeze.json", "questions.jsonl", "runs.jsonl", "RUN_FINISHED.json")}
    if args.reviews:
        paths["reviews"] = args.reviews
    input_hashes = {name: file_hash(path) for name, path in paths.items()}
    if cases_path:
        suite = read_suite(cases_path)
        if suite.get("archive"):
            archived_paths = archived_sources(suite)
            paths.update(archived_paths)
            input_hashes.update({name: file_hash(path) for name, path in archived_paths.items()})
            all_drafts, controls = load_archived_cases(suite, archived_paths)
            snapshot_id, original_model = suite["suite_id"], suite["archived_model"]
            input_kind = "historical_regressions"
        else:
            snapshot_id, all_drafts, controls = load_cases(cases_path)
            original_model, input_kind = None, "authored_controls"
    else:
        snapshot = read_snapshot(paths["freeze.json"])
        snapshot_id = snapshot.get("snapshot_id", snapshot["fingerprint"])
        original_model = snapshot["state"].get("model_id")
        all_drafts = [b for b, _ in load_pairs(args.frozen, snapshot)]
        controls, input_kind = {}, "experiment_snapshot"
    ids = {b["run_id"] for b in all_drafts}
    if len(ids) != len(all_drafts):
        raise DataError("Log có trùng mã bản B")
    selected_ids = set(args.question_id or ())
    if selected_ids - {b["question_id"] for b in all_drafts}:
        raise DataError("Có question_id ngoài snapshot")
    drafts = [b for b in all_drafts if not selected_ids or b["question_id"] in selected_ids]
    config = drafts[0]["config"]
    if any(b["config"] != config or b["config_version"] != digest(config) for b in drafts):
        raise DataError("Cấu hình B không nhất quán")
    scores = read_draft_scores(args.reviews, all_drafts)
    candidate_files = source_hashes(ROOT / "src")

    def check_inputs():
        if (input_hashes != {name: file_hash(path) for name, path in paths.items()}
                or candidate_files != source_hashes(ROOT / "src")):
            raise DataError("Dữ liệu đầu vào hoặc mã ứng viên đã đổi trong khi so sánh")

    with baseline_verifier(args.baseline_ref) as (baseline, baseline_identity):
        verifiers = {"baseline": baseline, "candidate": verify}
        cases = [case_identity(b) for b in drafts]
        for case, b in zip(cases, drafts):
            if controls:
                case["control"] = controls[b["question_id"]]
            case["planned_units"] = {
                name: len(module.proposition_units(b["draft_claims"])[0]) if b["status"] == "answer" else 0
                for name, module in verifiers.items()}
        plan = {"snapshot": snapshot_id, "snapshot_model": original_model, "input_hashes": input_hashes,
                "input_kind": input_kind,
                "config_sha256": digest(config), "baseline": baseline_identity,
                "candidate": {"verifier_prompt": verify.prompt_version(), "source_files": candidate_files},
                "cases": cases, "max_verification_steps_before_transport_retries":
                    2 * sum(b["status"] == "answer" for b in drafts)}
        check_inputs()
        args.out.mkdir(parents=True, exist_ok=False)
        write_json(args.out / "plan.json", plan)
        if not args.live:
            return plan
        load_environment()
        client = GeminiClient(config) if plan["max_verification_steps_before_transport_retries"] else None
        try:
            results = {name: [] for name in verifiers}
            pipelines = {name: Pipeline(None, client, config, log_path=args.out / (name + ".jsonl"))
                         for name in verifiers}
            rows = []
            answered = 0
            for b, case in zip(drafts, cases):
                row = dict(case)
                if b["run_id"] in scores:
                    row["b_review"] = scores[b["run_id"]]
                # Balance which verifier calls the shared model first.
                order = tuple(reversed(verifiers)) if answered % 2 else tuple(verifiers)
                answered += b["status"] == "answer"
                row["execution_order"] = list(order)
                for name in order:
                    c = pipelines[name].verify_b(b, verifier=verifiers[name])
                    if (c["error"] or {}).get("type") == "LogError":
                        raise DataError("Không ghi được log kiểm chứng: " + name)
                    row[name] = result_row(b, c, verifiers[name])
                    results[name].append(c)
                rows.append(row)
                print(b["question_id"], b["repetition"], row["baseline"]["status"], row["candidate"]["status"], flush=True)
            check_inputs()
            transitions = Counter((r["baseline"]["status"], r["candidate"]["status"]) for r in rows)
            summary = {"plan_sha256": file_hash(args.out / "plan.json"), "cases": len(rows),
                       "comparison_model": getattr(client, "model_id", None),
                       "transitions": [{"baseline": before, "candidate": after, "count": count}
                                       for (before, after), count in sorted(transitions.items())],
                       "metrics": {name: metrics(drafts, records, scores) for name, records in results.items()},
                       "rows": rows}
            if controls:
                summary["control_outcomes"] = {
                    name: {
                        expected: dict(Counter(r[name]["status"] for r in rows
                                               if r["control"]["expected_c_status"] == expected))
                        for expected in ("answer", "insufficient_evidence")
                    } for name in verifiers
                }
            write_table(args.out / "summary.md", rows)
            write_json(args.out / "summary.json", summary)
            return summary
        finally:
            if client is not None:
                client.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    inputs = parser.add_mutually_exclusive_group(required=True)
    inputs.add_argument("--frozen", type=Path)
    inputs.add_argument("--cases", type=Path, help="Bộ ca đã khóa, dùng bản B viết tay hoặc từ log lịch sử")
    parser.add_argument("--baseline-ref", required=True, help="Mốc Git cục bộ đáng tin cậy của verifier cũ")
    parser.add_argument("--out", required=True, type=Path, help="Thư mục kết quả mới")
    parser.add_argument("--reviews", type=Path, help="Phiếu chấm B đã có. Có thể dùng tệp phiếu A/B/C của snapshot.")
    parser.add_argument("--question-id", action="append", help="Chọn câu trong snapshot, có thể lặp đối số")
    parser.add_argument("--live", action="store_true", help="Gọi Gemini. Mặc định chỉ xuất plan.json.")
    args = parser.parse_args()
    try:
        compare(args)
    except (DataError, OSError) as error:
        parser.exit(1, str(error) + "\n")


if __name__ == "__main__":
    main()
