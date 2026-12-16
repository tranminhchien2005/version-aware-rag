"""In-memory keyword ranking for the active documentation snapshot."""
import sqlite3
from threading import Lock

from ..verification.evidence import chunk_body


CANDIDATE_COUNT = 20


class KeywordIndex:
    def __init__(self, chunks):
        self.chunks = chunks
        self._connection = None
        self._unavailable = False
        self._lock = Lock()

    def _build(self):
        connection = sqlite3.connect(":memory:", check_same_thread=False)
        try:
            connection.execute("CREATE VIRTUAL TABLE passages USING fts5("
                               "body, version UNINDEXED, tokenize='porter unicode61')")
            with connection:
                connection.executemany("INSERT INTO passages(rowid, body, version) VALUES (?, ?, ?)",
                    ((i + 1, chunk_body(c), c["source_version"]) for i, c in enumerate(self.chunks)
                     if c["evidence_role"] == "ordinary" and not c.get("atomic_version_note")))
        except sqlite3.Error as exc:
            connection.close()
            if str(exc) == "no such module: fts5":
                self._unavailable = True
                return
            raise
        self._connection = connection

    def search(self, terms, version):
        # Use quoted phrases as FTS input. SQL parameters also keep query text out of SQL syntax.
        expression = " OR ".join('"' + term.replace('"', '""') + '"' for term in terms)
        if not expression:
            return []
        with self._lock:
            if self._connection is None and not self._unavailable:
                self._build()
            if self._connection is None:
                return []
            rows = self._connection.execute(
                "SELECT rowid FROM passages WHERE passages MATCH ? AND (? IS NULL OR version = ?) "
                "ORDER BY rank, rowid LIMIT ?", (expression, version, version, CANDIDATE_COUNT))
            return [rowid - 1 for rowid, in rows]


def reciprocal_rank_fusion(semantic, lexical, limit):
    """Combine two rankings without comparing cosine with the BM25 scale."""
    scores = {}
    for ranking in (semantic, lexical):
        for rank, index in enumerate(ranking, 1):
            scores[index] = scores.get(index, 0.0) + 1 / (10 + rank)
    return sorted(scores, key=scores.__getitem__, reverse=True)[:limit]
