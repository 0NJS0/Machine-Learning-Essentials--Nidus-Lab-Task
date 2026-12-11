"""pgvector storage: schema, ingest, and hybrid (vector + keyword) search."""

from __future__ import annotations

import re
from dataclasses import dataclass

import numpy as np
import psycopg
from pgvector.psycopg import register_vector
from psycopg.rows import dict_row

from app.chunking import Chunk

RRF_K = 60  # standard reciprocal-rank-fusion constant
CANDIDATES = 20  # taken from each search before fusing

LABEL_RE = re.compile(r"\b(Table|Figure|Equation)\s+([0-9A]+\.\d+\.\d+)", re.I)


class StoreError(RuntimeError):
    """Database unreachable, extension missing, or index out of date."""


@dataclass
class Hit:
    chunk: Chunk
    # cosine similarity from the vector search; 0 if only keyword search found it,
    # None if the question could not be embedded at all (keyword-only search)
    similarity: float | None
    score: float  # fused rank score


def connect(url: str) -> psycopg.Connection:
    try:
        conn = psycopg.connect(url, autocommit=True, row_factory=dict_row, connect_timeout=5)
    except psycopg.OperationalError as exc:
        raise StoreError(f"cannot connect to the database: {exc}".splitlines()[0]) from exc
    try:
        register_vector(conn)
    except psycopg.ProgrammingError:
        pass  # extension not created yet; ingest creates it
    return conn


def ensure_extension(conn: psycopg.Connection) -> None:
    try:
        conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
    except psycopg.Error as exc:
        raise StoreError(
            "the pgvector extension is missing and this user cannot create it. "
            "Run `CREATE EXTENSION vector;` once as a superuser in this database."
        ) from exc
    register_vector(conn)


def create_schema(conn: psycopg.Connection, dim: int, embed_model: str) -> None:
    conn.execute("DROP TABLE IF EXISTS chunks")
    conn.execute("CREATE TABLE IF NOT EXISTS meta (key text PRIMARY KEY, value text NOT NULL)")
    # No ANN index: ~200 rows are scanned exactly in well under a millisecond,
    # and HNSW in pgvector cannot index vectors wider than 2000 dimensions.
    conn.execute(f"""
        CREATE TABLE chunks (
            id text PRIMARY KEY,
            type text NOT NULL,
            section text NOT NULL,
            page int NOT NULL,
            label text NOT NULL DEFAULT '',
            title text NOT NULL DEFAULT '',
            text text NOT NULL,
            crop text NOT NULL DEFAULT '',
            embedding vector({dim}) NOT NULL,
            tsv tsvector GENERATED ALWAYS AS (
                setweight(to_tsvector('english', label || ' ' || title), 'A') ||
                setweight(to_tsvector('english', text), 'B')
            ) STORED
        )""")
    conn.execute("CREATE INDEX chunks_tsv ON chunks USING gin (tsv)")
    conn.execute(
        "INSERT INTO meta VALUES ('embed_model', %s), ('embed_dim', %s) "
        "ON CONFLICT (key) DO UPDATE SET value = EXCLUDED.value",
        (embed_model, str(dim)),
    )


def insert_chunks(conn: psycopg.Connection, chunks: list[Chunk], vectors: list[list[float]]) -> None:
    with conn.cursor() as cur:
        cur.executemany(
            "INSERT INTO chunks (id, type, section, page, label, title, text, crop, embedding) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)",
            [(c.id, c.type, c.section, c.page, c.label, c.title, c.text, c.crop, np.array(v, dtype=np.float32))
             for c, v in zip(chunks, vectors)],
        )


def index_info(conn: psycopg.Connection) -> dict:
    """{'embed_model':..., 'embed_dim':..., 'chunks': n}, or {} if not ingested."""
    try:
        meta = {r["key"]: r["value"] for r in conn.execute("SELECT key, value FROM meta")}
        n = conn.execute("SELECT count(*) AS n FROM chunks").fetchone()["n"]
    except psycopg.errors.UndefinedTable:
        return {}
    return {**meta, "chunks": n}


def _row_to_chunk(r: dict) -> Chunk:
    return Chunk(id=r["id"], type=r["type"], section=r["section"], page=r["page"],
                 label=r["label"], title=r["title"], text=r["text"], crop=r["crop"])


KEYWORD_ONLY = """
    WITH query AS (
        SELECT nullif(replace(plainto_tsquery('english', %(text)s)::text, '&', '|'), '')::tsquery AS tq
    )
    SELECT c.*, ts_rank_cd(tsv, tq) AS score
    FROM chunks c, query WHERE tq IS NOT NULL AND tsv @@ tq
    ORDER BY score DESC LIMIT %(top)s
"""


def search(conn: psycopg.Connection, question: str, qvec: list[float] | None, top_k: int) -> list[Hit]:
    """Hybrid search; keyword-only when the question has no embedding (qvec None)."""
    if qvec is None:
        rows = conn.execute(KEYWORD_ONLY, {"text": question, "top": top_k}).fetchall()
        hits = [Hit(_row_to_chunk(r), None, float(r["score"])) for r in rows]
        return _add_named(conn, question, hits, top_k)
    q = np.array(qvec, dtype=np.float32)
    rows = conn.execute(
        """
        WITH v AS (
            SELECT id, 1 - (embedding <=> %(q)s) AS sim,
                   row_number() OVER (ORDER BY embedding <=> %(q)s) AS r
            FROM chunks ORDER BY embedding <=> %(q)s LIMIT %(n)s
        ),
        query AS (  -- OR the question's words together instead of AND
            SELECT nullif(replace(plainto_tsquery('english', %(text)s)::text, '&', '|'), '')::tsquery AS tq
        ),
        k AS (
            SELECT id, row_number() OVER (ORDER BY ts_rank_cd(tsv, tq) DESC) AS r
            FROM chunks, query WHERE tq IS NOT NULL AND tsv @@ tq
            ORDER BY ts_rank_cd(tsv, tq) DESC LIMIT %(n)s
        )
        SELECT c.*, coalesce(v.sim, 0) AS sim,
               coalesce(1.0 / (%(rrf)s + v.r), 0) + coalesce(1.0 / (%(rrf)s + k.r), 0) AS score
        FROM chunks c
        LEFT JOIN v ON v.id = c.id
        LEFT JOIN k ON k.id = c.id
        WHERE v.id IS NOT NULL OR k.id IS NOT NULL
        ORDER BY score DESC
        LIMIT %(top)s
        """,
        {"q": q, "text": question, "n": CANDIDATES, "rrf": RRF_K, "top": top_k},
    ).fetchall()
    hits = [Hit(_row_to_chunk(r), float(r["sim"]), float(r["score"])) for r in rows]
    return _add_named(conn, question, hits, top_k)


def _add_named(conn, question: str, hits: list[Hit], top_k: int) -> list[Hit]:
    # A question that names "Table 3.5.1" or "Figure 7.1.1" always gets that chunk.
    named = {f"{m.group(1).title()} {m.group(2).upper()}" for m in LABEL_RE.finditer(question)}
    if named:
        have = {h.chunk.label for h in hits}
        extra = conn.execute(
            "SELECT * FROM chunks WHERE label = ANY(%s)", (list(named - have),)
        ).fetchall()
        hits = [Hit(_row_to_chunk(r), 1.0, 1.0) for r in extra] + hits
        hits = hits[:top_k]
    return hits
