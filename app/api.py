"""FastAPI app: POST /ask, POST /ask/stream, the web page and the crops."""

from __future__ import annotations

import json
import logging
from contextlib import asynccontextmanager
from typing import Literal

import psycopg
from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pgvector.psycopg import register_vector
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool
from pydantic import BaseModel, Field, field_validator

from app import store
from app.answer import Pipeline
from app.config import ROOT, get_settings
from app.openrouter import ContentRejected, LLMError, OpenRouter

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
log = logging.getLogger("pdfbot")
STATIC = ROOT / "app" / "static"


class AskIn(BaseModel):
    question: str = Field(..., max_length=1000)

    @field_validator("question")
    @classmethod
    def not_blank(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("question must not be empty")
        return v


class Source(BaseModel):
    section: str
    page: int
    type: Literal["text", "table", "figure", "formula"]
    label: str


class AskOut(BaseModel):
    answer: str
    sources: list[Source]


def check_index(settings) -> dict:
    """Make sure the index exists and matches EMBED_MODEL; build it if allowed."""
    conn = store.connect(settings.database_url)
    try:
        info = store.index_info(conn)
    finally:
        conn.close()
    if not info or not info.get("chunks"):
        if not settings.auto_ingest:
            raise store.StoreError("the index is empty: run `python -m app.ingest` first")
        from app.ingest import ingest
        log.warning("index is empty: running ingest (one-off, about a minute)")
        ingest(settings)
        conn = store.connect(settings.database_url)
        try:
            info = store.index_info(conn)
        finally:
            conn.close()
    if info.get("embed_model") != settings.embed_model:
        raise store.StoreError(
            f"index was built with {info.get('embed_model')!r} but EMBED_MODEL is "
            f"{settings.embed_model!r}; re-run `python -m app.ingest`"
        )
    log.info("index ready: %s chunks, %s (%s dims)", info["chunks"], info["embed_model"], info["embed_dim"])
    return info


def build_pipeline(settings) -> tuple[Pipeline, ConnectionPool]:
    client = OpenRouter(settings)
    check_index(settings)  # before the pool: register_vector needs the extension

    pool = ConnectionPool(
        settings.database_url, min_size=1, max_size=5, open=False, timeout=10,
        kwargs={"autocommit": True, "row_factory": dict_row}, configure=register_vector,
    )
    try:
        pool.open(wait=True, timeout=15)
    except Exception as exc:
        raise store.StoreError(f"cannot reach the database at startup: {exc}") from exc

    def search(question: str):
        try:
            qvec = client.embed([question], attempts=2)[0]
        except ContentRejected:  # filter false positive: fall back to keywords only
            log.warning("question embedding rejected by content filter; keyword-only search")
            qvec = None
        try:
            with pool.connection() as conn:
                return store.search(conn, question, qvec, settings.top_k)
        except (psycopg.Error, TimeoutError) as exc:
            raise store.StoreError(f"database error: {exc}".splitlines()[0]) from exc

    return Pipeline(search, client, settings.models, settings.min_similarity), pool


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    if getattr(app.state, "pipeline", None) is None:  # tests inject their own
        app.state.pipeline, app.state.pool = build_pipeline(settings)
    yield
    pool = getattr(app.state, "pool", None)
    if pool is not None:
        pool.close()


app = FastAPI(title="Machine Learning Essentials PDF chatbot", lifespan=lifespan)
app.mount("/crops", StaticFiles(directory=ROOT / "data" / "crops"), name="crops")


@app.exception_handler(LLMError)
async def llm_down(_: Request, exc: LLMError):
    log.error("LLM failure: %s", exc)
    return JSONResponse(status_code=503, content={"detail": "LLM unavailable, try again"})


@app.exception_handler(store.StoreError)
async def db_down(_: Request, exc: store.StoreError):
    log.error("store failure: %s", exc)
    return JSONResponse(status_code=503, content={"detail": "search index unavailable, try again"})


@app.get("/", include_in_schema=False)
def index():
    return FileResponse(STATIC / "index.html")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/ask", response_model=AskOut)
def ask(body: AskIn, request: Request):
    result = request.app.state.pipeline.ask(body.question)
    return AskOut(answer=result.answer, sources=result.sources)


@app.post("/ask/stream")
def ask_stream(body: AskIn, request: Request):
    """Server-sent events: `sources`, then `token`s, then `done` (or `error`)."""
    pipeline: Pipeline = request.app.state.pipeline

    def events():
        try:
            for event, data in pipeline.run(body.question):
                yield f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"
        except (LLMError, store.StoreError) as exc:
            log.error("stream failure: %s", exc)
            msg = "LLM unavailable, try again" if isinstance(exc, LLMError) else "search index unavailable, try again"
            yield f"event: error\ndata: {json.dumps({'detail': msg})}\n\n"

    return StreamingResponse(events(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})
