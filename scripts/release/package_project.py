"""Package source/data for handover, excluding secrets, runtimes and caches."""
import argparse
import os
import subprocess
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from src.core.common import ROOT, DataError, load_config, load_environment


def contains_secret(path, secrets):
    if not secrets:
        return False
    overlap_size = max(map(len, secrets)) - 1
    overlap = b""
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            data = overlap + block
            if any(secret in data for secret in secrets):
                return True
            overlap = data[-overlap_size:] if overlap_size else b""
    return False


def embedding_snapshot(root, config):
    revision = config.get("embedding_revision")
    model = config.get("embedding_model")
    if not isinstance(revision, str) or not revision or not isinstance(model, str) or not model:
        raise DataError("Cần cố định embedding_model và embedding_revision để đóng gói model.")
    hub = root / ".cache/huggingface/hub"
    snapshot = hub / ("models--" + model.replace("/", "--")) / "snapshots" / revision
    if not snapshot.resolve().is_relative_to(hub.resolve()):
        raise DataError("Đường dẫn snapshot embedding nằm ngoài bộ nhớ đệm của gói.")
    if not all((snapshot / name).is_file() for name in ("model.safetensors", "modules.json")):
        raise DataError("Thiếu snapshot embedding cố định trong gói. Dùng --include-embedding-model khi đóng gói.")
    return snapshot


def published_files(root):
    """Use the checked-in handover list when packaging from an extracted ZIP."""
    if (root / ".git").exists():
        names = subprocess.check_output(["git", "ls-files", "-z", "--", "results", "docs"], cwd=root)
        return set(names.decode("utf-8").split("\0"))
    manifest = root / "scripts/release/published_files.txt"
    return set(manifest.read_text(encoding="utf-8").splitlines()) if manifest.is_file() else set()


def main():
    load_environment(ROOT)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT.parent / "rag_phien_ban_ban_giao.zip")
    parser.add_argument("--include-embedding-model", action="store_true",
                        help="Kèm snapshot embedding cố định để tra cứu offline sau khi cài thư viện")
    args = parser.parse_args()
    target = args.out.resolve()
    if target.exists():
        raise DataError("Gói đã tồn tại. Dùng --out để chọn tên mới.")
    allowed_roots = {"src", "scripts", "tests", "docs", "data", "results", "examples", "pages", ".streamlit"}
    allowed_files = {"README.md", "config.json", "cloud_corpus.json", "requirements.txt", "requirements.lock.txt", "setup.ps1", "run_app.cmd", "app.py", ".gitignore", ".gitattributes", ".env.example"}
    secrets = [os.environ.get(k, "").encode("utf-8") for k in ("GEMINI_API_KEY", "GOOGLE_API_KEY") if os.environ.get(k)]
    allowed_files.add("requirements.translation.txt")
    # Include local indexes and raw sources, but only published reports and docs.
    published = published_files(ROOT)
    selected = []
    for workflow in sorted((ROOT / ".github/workflows").glob("*.yml")):
        selected.append((workflow, ROOT.name + "/" + workflow.relative_to(ROOT).as_posix()))
    model_names = set()
    if args.include_embedding_model:
        snapshot = embedding_snapshot(ROOT, load_config(ROOT))
        for path in sorted(snapshot.rglob("*")):
            if path.is_file():
                name = ROOT.name + "/" + path.relative_to(ROOT).as_posix()
                selected.append((path, name))
                model_names.add(name)
    for folder, directories, names in os.walk(ROOT):
        relative = Path(folder).relative_to(ROOT)
        directories[:] = [d for d in directories if d not in {".venv", ".cache", ".git", ".local", "__pycache__"}
                          and not (relative == Path("results") and d in {"runs", "frozen"})
                          and not (relative == Path("data/corpus") and d == "corpora")
                          and not (relative == Path("results/experiments") and d in {"runs", "frozen"})
                          and (relative != Path(".") or d in allowed_roots)]
        for name in names:
            path = Path(folder) / name
            rel = path.relative_to(ROOT)
            if relative == Path(".") and name not in allowed_files:
                continue
            if rel.parts[0] in {"results", "docs"} and rel.as_posix() not in published:
                continue
            if rel.as_posix() in {"data/benchmarks/dev_evidence_candidates.jsonl",
                                  "data/corpus/history_review_draft.json", "data/sources/sources_extended.json"}:
                continue
            if name in {"secrets.toml", ".env", "application.jsonl"} or name.endswith((".pyc", ".pyo", ".tmp")):
                continue
            selected.append((path, ROOT.name + "/" + rel.as_posix()))
    for path, _ in selected:
        if contains_secret(path, secrets):
            raise DataError("Phát hiện khóa trong file được đóng gói; kiểm tra tại máy trước khi bàn giao")
    with ZipFile(target, "x", compression=ZIP_DEFLATED) as archive:
        for path, name in selected:
            archive.write(path, name)
    with ZipFile(target) as archive:
        if archive.testzip() is not None or any(
                name.endswith("/.env") or "/.venv/" in name or ("/.cache/" in name and name not in model_names)
                for name in archive.namelist()):
            raise DataError("Gói bàn giao không hợp lệ")
    print("Đã tạo {} ({} file, {} byte), {} file snapshot embedding.".format(
        target, len(selected), target.stat().st_size, len(model_names)))


if __name__ == "__main__":
    main()
