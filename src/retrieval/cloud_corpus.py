"""Install the published search index on deployments without local data."""
import hashlib
import os
import re
import shutil
import tarfile
from pathlib import Path
from tempfile import TemporaryDirectory

import requests
from filelock import FileLock, Timeout

from ..core.common import DataError, read_json
from ..core.runtime import INDEX_FILES

MANIFEST = "cloud_corpus.json"
CORPUS_FILES = (*INDEX_FILES, "data/corpus/index/api_symbols.json", "data/corpus/parents.jsonl", "data/corpus/manifest.json")
BLOCK_SIZE = 1024 * 1024


def cloud_corpus_enabled(root):
    setting = os.environ.get("RAG_CLOUD_CORPUS")
    if setting is not None:
        return setting.strip() == "1"
    return root.is_relative_to(Path("/mount/src")) or root.is_relative_to(Path("/app"))


def _download(manifest, target):
    checksum = hashlib.sha256()
    received = 0
    with requests.get(manifest["url"], stream=True, timeout=(10, 30)) as response, target.open("wb") as output:
        response.raise_for_status()
        for block in response.iter_content(chunk_size=BLOCK_SIZE):
            received += len(block)
            if received > manifest["size"]:
                raise DataError("Gói chỉ mục vượt kích thước đã công bố.")
            checksum.update(block)
            output.write(block)
    if received != manifest["size"] or checksum.hexdigest() != manifest["sha256"]:
        raise DataError("Gói chỉ mục tải về không khớp kích thước hoặc mã SHA-256 đã công bố.")


def _extract(archive_path, target):
    seen = set()
    with tarfile.open(archive_path, "r|gz") as archive:
        for member in archive:
            # Published releases used data/ before the corpus directory was introduced.
            name = member.name
            if name not in CORPUS_FILES and name.startswith("data/"):
                name = "data/corpus/" + name.removeprefix("data/")
            if name not in CORPUS_FILES:
                continue
            if not member.isfile() or name in seen:
                raise DataError("Gói chỉ mục chứa tệp không hợp lệ hoặc bị trùng.")
            seen.add(name)
            path = target / name
            path.parent.mkdir(parents=True, exist_ok=True)
            with archive.extractfile(member) as source, path.open("wb") as output:
                shutil.copyfileobj(source, output, length=BLOCK_SIZE)
    if seen != set(CORPUS_FILES):
        raise DataError("Gói chỉ mục thiếu tệp cần thiết để tra cứu.")


def provision_cloud_corpus(root):
    try:
        manifest = read_json(root / MANIFEST)
        if (not re.fullmatch(r"[0-9a-f]{64}", manifest["sha256"])
                or not manifest["url"].startswith("https://")
                or type(manifest["size"]) is not int or manifest["size"] <= 0):
            raise ValueError("Invalid manifest")
    except (KeyError, OSError, TypeError, ValueError, AttributeError) as exc:
        raise DataError("Cấu hình gói chỉ mục cloud không hợp lệ.") from exc

    cache = root / ".cache/cloud-corpus"
    destination = cache / manifest["sha256"]
    try:
        cache.mkdir(parents=True, exist_ok=True)
        with FileLock(str(destination) + ".lock", timeout=180):
            if all((destination / name).is_file() for name in CORPUS_FILES):
                return destination
            with TemporaryDirectory(dir=cache) as temporary:
                work = Path(temporary)
                archive = work / "corpus.tar.gz"
                extracted = work / "corpus"
                _download(manifest, archive)
                _extract(archive, extracted)
                if destination.exists():
                    destination.replace(work / "previous")
                extracted.replace(destination)
    except (OSError, requests.RequestException, tarfile.TarError, Timeout) as exc:
        raise DataError("Không tải hoặc mở được gói chỉ mục cloud. Vui lòng thử lại sau.") from exc
    return destination
