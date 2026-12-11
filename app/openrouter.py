"""Thin OpenRouter client: chat (streamed, with model fallbacks) and embeddings."""

from __future__ import annotations

import base64
import json
import time
from collections.abc import Iterator

import httpx

from app.config import Settings


class LLMError(RuntimeError):
    """Every configured model failed (rate limit, timeout, bad output...)."""


class DailyLimit(LLMError):
    """OpenRouter's free-model daily quota is used up; retrying only wastes time."""


def check_daily_limit(status: int, body: str) -> None:
    if status == 429 and "per-day" in body:
        raise DailyLimit("OpenRouter free-model daily limit reached; it resets at 00:00 UTC")


class ContentRejected(LLMError):
    """The provider's content-safety screen refused the input (HTTP 422).

    The free Nemotron embedding endpoint does this, every time, for a few
    harmless passages of the book (e.g. Definition 1.3.1).
    """


RETRYABLE = {408, 429, 500, 502, 503, 504}


class OpenRouter:
    def __init__(self, settings: Settings):
        if not settings.openrouter_api_key:
            raise LLMError("OPENROUTER_API_KEY is not set (copy .env.example to .env)")
        self.s = settings
        self.http = httpx.Client(
            base_url=settings.openrouter_base_url,
            timeout=settings.llm_timeout_s,
            headers={
                "Authorization": f"Bearer {settings.openrouter_api_key}",
                "X-Title": "PDF chatbot",
            },
        )

    # ------------------------------------------------------------ embeddings
    def embed(self, texts: list[str], batch: int = 32, attempts: int = 7) -> list[list[float]]:
        """Embed texts. Ingest can wait out rate limits; questions pass attempts=2."""
        out: list[list[float]] = []
        for i in range(0, len(texts), batch):
            part = texts[i : i + batch]
            data = self._post_json("/embeddings", {"model": self.s.embed_model, "input": part}, attempts)
            rows = sorted(data["data"], key=lambda r: r["index"])
            out.extend(r["embedding"] for r in rows)
        return out

    # ------------------------------------------------------------ chat
    def stream_chat(self, messages: list[dict], models: list[str] | None = None,
                    temperature: float = 0.0) -> Iterator[tuple[str, str]]:
        """Yield (model, text_delta). Falls through `models` until one starts streaming.

        Once a model has produced text we stay with it: switching models halfway
        through an answer would splice two different answers together.
        """
        errors = []
        for model in models or self.s.models:
            started = False
            try:
                for delta in self._stream_one(model, messages, temperature):
                    started = True
                    yield model, delta
            except (httpx.HTTPError, LLMError, json.JSONDecodeError) as exc:
                if started:
                    raise LLMError(f"{model} failed mid-answer: {exc}") from exc
                errors.append(f"{model}: {exc}")
                continue
            if started:
                return
            errors.append(f"{model}: empty response")
        raise LLMError("; ".join(errors) or "no model configured")

    def chat(self, messages: list[dict], models: list[str] | None = None) -> str:
        return "".join(d for _, d in self.stream_chat(messages, models))

    def describe_image(self, png: bytes, prompt: str, model: str | None = None) -> str:
        url = "data:image/png;base64," + base64.b64encode(png).decode()
        msg = [{"role": "user", "content": [
            {"type": "text", "text": prompt},
            {"type": "image_url", "image_url": {"url": url}},
        ]}]
        models = [model] if model else [self.s.vision_model, *[m for m in self.s.models if m != self.s.vision_model]]
        last: Exception | None = None
        for attempt in range(3):  # free endpoints are often briefly rate-limited
            try:
                parts = list(self.stream_chat(msg, models=models))
                self.last_model = parts[0][0] if parts else ""
                return "".join(d for _, d in parts)
            except LLMError as exc:
                last = exc
                time.sleep(10 * (attempt + 1))
        raise LLMError(f"image description failed: {last}")

    # ------------------------------------------------------------ plumbing
    def _stream_one(self, model: str, messages: list[dict], temperature: float) -> Iterator[str]:
        body = {"model": model, "messages": messages, "temperature": temperature, "stream": True}
        with self.http.stream("POST", "/chat/completions", json=body) as r:
            if r.status_code != 200:
                r.read()
                check_daily_limit(r.status_code, r.text)
                raise LLMError(f"HTTP {r.status_code}: {r.text[:200]}")
            for line in r.iter_lines():
                if not line.startswith("data: "):
                    continue  # SSE comments such as ": OPENROUTER PROCESSING"
                payload = line[6:]
                if payload == "[DONE]":
                    return
                event = json.loads(payload)
                if "error" in event:
                    raise LLMError(str(event["error"].get("message", event["error"]))[:200])
                choices = event.get("choices") or [{}]
                delta = (choices[0].get("delta") or {}).get("content")
                if delta:
                    yield delta

    def _post_json(self, path: str, body: dict, attempts: int = 7) -> dict:
        for attempt in range(attempts):
            try:
                r = self.http.post(path, json=body)
            except httpx.HTTPError as exc:
                err = str(exc)
            else:
                if r.status_code == 200:
                    data = r.json()
                    if "error" in data:
                        err = str(data["error"])[:200]
                    else:
                        return data
                elif r.status_code == 422 and "safety" in r.text:
                    raise ContentRejected(f"HTTP 422: {r.text[:200]}")
                elif check_daily_limit(r.status_code, r.text) or r.status_code not in RETRYABLE:
                    raise LLMError(f"HTTP {r.status_code}: {r.text[:200]}")
                else:
                    err = f"HTTP {r.status_code}"
            time.sleep(min(60, 5 * 2 ** attempt))  # 5, 10, 20, 40, 60, 60 s
        raise LLMError(f"{path} failed after {attempts} attempts: {err}")
