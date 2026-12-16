import hashlib
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from src.core.common import file_hash
from src.core.file_cache import cached_file_hash


class FileHashCacheTests(unittest.TestCase):
    def test_unchanged_revision_skips_reading(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "chunks.jsonl"
            path.write_bytes(b"before")
            expected = file_hash(path)
            with (patch("src.core.file_cache._signature", return_value=("revision",)),
                  patch("src.core.file_cache.hashlib.file_digest", wraps=hashlib.file_digest) as hash_stream):
                self.assertEqual(cached_file_hash(path), expected)
                self.assertEqual(cached_file_hash(path), expected)
                self.assertEqual(hash_stream.call_count, 1)

    def test_same_size_edit_with_restored_mtime_invalidates(self):
        with tempfile.TemporaryDirectory() as temporary:
            for name in ("chunks.jsonl", "vectors.npy", "meta.json", "api_symbols.json"):
                with self.subTest(name=name):
                    path = Path(temporary) / name
                    path.write_bytes(b"before")
                    old = path.stat()
                    expected = file_hash(path)
                    self.assertEqual(cached_file_hash(path), expected)
                    path.write_bytes(b"after!")
                    os.utime(path, ns=(old.st_atime_ns, old.st_mtime_ns))
                    self.assertEqual(cached_file_hash(path), hashlib.sha256(b"after!").hexdigest())

    def test_replacement_removal_and_recreation_do_not_reuse_old_content_hash(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "vectors.npy"
            path.write_bytes(b"before")
            old = path.stat()
            first = cached_file_hash(path)
            replacement = path.with_suffix(".new")
            replacement.write_bytes(b"after!")
            os.utime(replacement, ns=(old.st_atime_ns, old.st_mtime_ns))
            replacement.replace(path)
            self.assertEqual(cached_file_hash(path), file_hash(path))
            self.assertNotEqual(cached_file_hash(path), first)
            path.unlink()
            with self.assertRaises(FileNotFoundError):
                cached_file_hash(path)
            path.write_bytes(b"newest")
            self.assertEqual(cached_file_hash(path), file_hash(path))

    def test_unavailable_revision_always_rehashes(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "source"
            path.write_bytes(b"before")
            with patch("src.core.file_cache._signature", return_value=None), patch(
                    "src.core.file_cache.hashlib.file_digest", wraps=hashlib.file_digest) as hash_stream:
                expected = hashlib.sha256(b"before").hexdigest()
                self.assertEqual(cached_file_hash(path), expected)
                self.assertEqual(cached_file_hash(path), expected)
                self.assertEqual(hash_stream.call_count, 2)

    def test_edit_during_hash_is_not_cached(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "chunks.jsonl"
            path.write_bytes(b"before")
            real_hash = hashlib.file_digest

            def edit_after_hash(stream, algorithm):
                value = real_hash(stream, algorithm)
                path.write_bytes(b"after!")
                return value

            with patch("src.core.file_cache.hashlib.file_digest", side_effect=edit_after_hash):
                cached_file_hash(path)
            self.assertEqual(cached_file_hash(path), file_hash(path))
