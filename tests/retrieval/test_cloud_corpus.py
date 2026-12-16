import hashlib
import io
import json
import tarfile
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from src.retrieval.cloud_corpus import CORPUS_FILES, MANIFEST, provision_cloud_corpus
from src.core.common import DataError


class CloudCorpusTests(unittest.TestCase):
    def test_failed_download_can_retry_and_successful_install_is_reused(self):
        content = io.BytesIO()
        with tarfile.open(fileobj=content, mode="w:gz") as archive:
            for name in CORPUS_FILES:
                member = tarfile.TarInfo(name.replace("data/corpus/", "data/"))
                member.size = 1
                archive.addfile(member, io.BytesIO(b"x"))
        blob = content.getvalue()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / MANIFEST).write_text(json.dumps({
                "url": "https://example.org/index", "size": len(blob),
                "sha256": hashlib.sha256(blob).hexdigest(),
            }))
            response = MagicMock()
            response.__enter__.return_value = response
            response.iter_content.side_effect = [[b"partial"], [blob]]
            with patch("src.retrieval.cloud_corpus.requests.get", return_value=response) as get:
                with self.assertRaises(DataError):
                    provision_cloud_corpus(root)
                installed = provision_cloud_corpus(root)
                self.assertEqual(provision_cloud_corpus(root), installed)
                self.assertEqual(get.call_count, 2)
            self.assertTrue(all((installed / name).read_bytes() == b"x" for name in CORPUS_FILES))
