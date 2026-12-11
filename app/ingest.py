"""PDF -> chunks -> embeddings -> pgvector.

    uv run python -m app.ingest          # rebuild the index
    uv run python -m app.ingest --dry    # print the chunks, no API or database
"""

from __future__ import annotations

import argparse
import json
import re
import sys

from app.chunking import Chunk, build_chunks
from app.config import Settings, get_settings
from app.extract import PDFReadError, read_book


def load_chunks(s: Settings) -> list[Chunk]:
    book = read_book(s.pdf_path)
    return build_chunks(book, s.data_dir / "figures.json")


def embed_all(client, chunks: list[Chunk]) -> tuple[list[list[float]], list[str]]:
    """Embed every chunk; work around content-safety false positives.

    A rejected chunk is embedded sentence by sentence and the accepted
    sentences' vectors are averaged; if none pass, its title is embedded.
    Returns the vectors and the ids of chunks that needed the workaround.
    """
    import numpy as np
    from app.openrouter import ContentRejected

    texts = [c.embed_text() for c in chunks]
    vectors: list[list[float]] = []
    patched: list[str] = []
    for i in range(0, len(texts), 32):
        try:
            vectors.extend(client.embed(texts[i : i + 32]))
            continue
        except ContentRejected:
            pass
        for c, text in zip(chunks[i : i + 32], texts[i : i + 32]):
            try:
                vectors.extend(client.embed([text]))
                continue
            except ContentRejected:
                patched.append(c.id)
            pieces = [p for p in re.split(r"(?<=[.!?])\s+|\n+", text) if len(p.split()) >= 3]
            ok = []
            for piece in pieces:
                try:
                    ok.extend(client.embed([piece]))
                except ContentRejected:
                    pass
            if not ok:
                ok = client.embed([f"{c.section}. {c.title}"])
            mean = np.mean(np.array(ok), axis=0)
            vectors.append((mean / np.linalg.norm(mean)).tolist())
    return vectors, patched


def ingest(s: Settings) -> int:
    from app.openrouter import OpenRouter
    from app import store

    chunks = load_chunks(s)
    client = OpenRouter(s)
    dim = len(client.embed(["dimension probe"])[0])
    print(f"{len(chunks)} chunks; {s.embed_model} gives {dim}-dimensional vectors", flush=True)
    vectors, patched = embed_all(client, chunks)
    if patched:
        print(f"content filter rejected {len(patched)} chunk(s), embedded by parts: {', '.join(patched)}", flush=True)

    conn = store.connect(s.database_url)
    store.ensure_extension(conn)
    with conn.transaction():
        store.create_schema(conn, dim, s.embed_model)
        store.insert_chunks(conn, chunks, vectors)
    conn.close()
    return len(chunks)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true", help="print chunks as JSON lines and stop")
    args = ap.parse_args()
    s = get_settings()
    try:
        if args.dry:
            for c in load_chunks(s):
                print(json.dumps(c.to_dict(), ensure_ascii=False))
            return
        n = ingest(s)
    except Exception as exc:
        from app.openrouter import LLMError
        from app.store import StoreError
        if isinstance(exc, (PDFReadError, LLMError, StoreError)):
            sys.exit(f"ingest failed: {exc}")
        raise
    print(f"indexed {n} chunks")


if __name__ == "__main__":
    main()
