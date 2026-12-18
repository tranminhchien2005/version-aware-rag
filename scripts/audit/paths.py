"""Locate inputs named in immutable manifests from the original repository."""
from src.core.common import ROOT, DataError, file_hash


# Only aliases referenced by historical audits. Never translate a checksum.
LEGACY_MODULES = {
    "scripts/check_choice_coverage.py": "scripts/audit/check_choice_coverage.py",
    "scripts/check_current_behavior.py": "scripts/audit/check_current_behavior.py",
    "scripts/check_deprecation.py": "scripts/audit/check_deprecation.py",
    "scripts/check_exception_transition.py": "scripts/audit/check_exception_transition.py",
    "scripts/check_history_answers.py": "scripts/audit/check_history_answers.py",
    "scripts/check_iso8601_qualifiers.py": "scripts/audit/check_iso8601_qualifiers.py",
    "scripts/check_removal_coverage.py": "scripts/audit/check_removal_coverage.py",
    "scripts/prepare_deprecation_transfer.py": "scripts/build/prepare_deprecation_transfer.py",
    "scripts/supplement_current_behavior.py": "scripts/evaluate/supplement_current_behavior.py",
    "src/claim_scope.py": "src/verification/claim_scope.py",
    "src/exception_transition.py": "src/verification/exception_transition.py",
    "src/generate.py": "src/generation/generate.py",
    "src/pipeline.py": "src/core/pipeline.py",
    "src/retrieve.py": "src/retrieval/retrieve.py",
    "src/verify.py": "src/verification/verify.py",
    "tests/test_claim_scope.py": "tests/verification/test_claim_scope.py",
    "tests/test_current_behavior_coverage.py": "tests/verification/test_current_behavior_coverage.py",
    "tests/test_proposition_verification.py": "tests/verification/test_proposition_verification.py"
}


# The verifier suite records the original names and verifies both SHA-256 hashes.
VERIFIER_INPUTS = {
    "results/version_differences_runs_20261127.jsonl": "data/benchmarks/verifier_archive/runs.jsonl",
    "results/answer_audits/version_differences_20261128/codex_reviews.jsonl": "data/benchmarks/verifier_archive/reviews.jsonl"
}


def relocated(name):
    if name in VERIFIER_INPUTS:
        return VERIFIER_INPUTS[name]
    if name in LEGACY_MODULES:
        return LEGACY_MODULES[name]
    if name.startswith("results/"):
        tail = name.removeprefix("results/")
        if tail.startswith(("experiments/", "audits/")):
            return name
        experiment = tail.startswith(("runs/", "frozen/", "test24", "expanded28", "dev_", "live_smoke",
                                      "version_differences", "deprecation_runs", "history_answer_fix_runs"))
        return ("results/experiments/" if experiment else "results/audits/") + tail
    if name.startswith("data/"):
        tail = name.removeprefix("data/")
        if tail.startswith(("corpus/", "sources/", "benchmarks/")):
            return name
        if tail.startswith(("raw/", "sources.", "sources_")):
            return "data/sources/" + tail
        if tail.startswith(("corpora/", "p13_", "qa312/", "index/", "history_candidates.",
                            "history_reviews.", "manifest.", "chunks.", "chunk_meta.", "parents.")):
            folder, sep, nested = tail.partition("/data/")
            return "data/corpus/" + folder + ("/" + relocated("data/" + nested) if sep else "")
        return "data/benchmarks/" + tail
    return name


def archived_path(name):
    """Map paths only. The recorded SHA-256 still has to match the actual file."""
    return ROOT / relocated(name)


def verify_archived_files(expected):
    """Verify the bytes at the current location using the original manifest keys."""
    for name, checksum in expected.items():
        path = archived_path(name)
        if not path.is_file():
            raise DataError(f"Thiếu tệp đối chiếu {name} tại {path}")
        if file_hash(path) != checksum:
            raise DataError(f"Sai SHA-256 của {name}. Cần dùng đúng snapshot đã đóng băng.")


def require_archive_inputs(parser, *paths):
    """Check historical inputs before opening an output directory or calling a provider."""
    missing = []
    for name in paths:
        path = ROOT / name
        if not path.is_file():
            missing.append((path.relative_to(ROOT) if path.is_relative_to(ROOT) else path).as_posix())
    if missing:
        parser.error(
            "Thiếu dữ liệu thí nghiệm lịch sử:\n  " + "\n  ".join(missing)
            + "\nKhôi phục đúng tệp gốc trước khi chạy lại. Xem commit e8b4ac6 cho các tệp đã công bố. "
            "Nhật ký và kho dữ liệu cục bộ cần bản lưu riêng."
        )
