import unicodedata
import unittest
from collections import defaultdict

from src.core.common import ROOT, read_jsonl


DATA = ROOT / "data/benchmarks"
FAMILIES = DATA / "p1_discovery_families/questions.jsonl"
DEV = DATA / "p1_discovery/dev.jsonl"
TRANSFER = DATA / "p1_discovery/test.jsonl"
NEW = DATA / "p1_transfer_20261213/questions.jsonl"
CANDIDATES = DATA / "p1_candidates_20261214/questions.jsonl"


def families(path):
    return {url.rsplit("/", 1)[-1].split(".")[0]
            for row in read_jsonl(path) for url in row["source_urls"]}


class DiscoverySetsTests(unittest.TestCase):
    def test_pairs_differ_only_in_spelling_and_identifiers(self):
        ids = set()
        for path, count in [(DEV, 16), (TRANSFER, 8), (FAMILIES, 12), (NEW, 12), (CANDIDATES, 12)]:
            groups = defaultdict(dict)
            for row in read_jsonl(path):
                qid = row.pop("question_id")
                self.assertNotIn(qid, ids)
                ids.add(qid)
                self.assertEqual(row["split"], "dev" if path in (DEV, CANDIDATES) else "test")
                pair = groups[row["group_id"]]
                spelling = row.pop("wording")
                self.assertNotIn(spelling, pair)
                pair[spelling] = row
            self.assertEqual(len(groups), count)
            for pair in groups.values():
                self.assertEqual(set(pair), {"accented", "ascii"})
                accented = pair["accented"]
                text = accented.pop("question").replace("đ", "d").replace("Đ", "D")
                folded = unicodedata.normalize("NFD", text).encode("ascii", "ignore").decode()
                self.assertEqual(folded, pair["ascii"].pop("question"))
                self.assertEqual(accented, pair["ascii"])

    def test_unseen_module_families(self):
        held_out = families(FAMILIES)
        self.assertEqual(len(held_out), 12)
        for path in [DEV, TRANSFER, DATA / "p1_vi_dev/questions.jsonl",
                     DATA / "p1_vi_multi_dev/questions.jsonl",
                     DATA / "vietnamese_holdout_20261202/questions.jsonl",
                     DATA / "vietnamese_hybrid_dev_20261202/questions.jsonl"]:
            self.assertFalse(held_out & families(path), path)

    def test_transfer_topics_are_separate_from_earlier_discovery_sets(self):
        topics = families(NEW)
        self.assertEqual(len(topics), 12)
        for path in [DEV, TRANSFER, FAMILIES, DATA / "p1_vi_dev/questions.jsonl",
                     DATA / "p1_vi_multi_dev/questions.jsonl",
                     DATA / "vietnamese_holdout_20261202/questions.jsonl",
                     DATA / "vietnamese_hybrid_dev_20261202/questions.jsonl"]:
            self.assertFalse(topics & families(path), path)

    def test_candidate_topics_do_not_repeat_earlier_modules(self):
        topics = families(CANDIDATES)
        self.assertEqual(len(topics), 12)
        for path in [NEW, DEV, TRANSFER, FAMILIES, DATA / "p1_vi_dev/questions.jsonl",
                     DATA / "p1_vi_multi_dev/questions.jsonl",
                     DATA / "vietnamese_holdout_20261202/questions.jsonl",
                     DATA / "vietnamese_hybrid_dev_20261202/questions.jsonl"]:
            self.assertFalse(topics & families(path), path)
