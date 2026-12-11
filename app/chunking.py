"""Turn the extracted book into retrieval chunks.

Rules (see README, "Chunking"):
* one chunk per table, figure, definition, worked example and numbered equation,
  so none of them is ever cut in half;
* ordinary prose is packed paragraph by paragraph inside one section, up to
  MAX_TOKENS, and never split mid-paragraph;
* exercises are not indexed (the extractor already drops them).
"""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path

from app.extract import Book, Paragraph

MAX_TOKENS = 400  # about one idea: a definition plus its explanation


@dataclass
class Chunk:
    id: str
    type: str  # text | table | figure | formula
    section: str
    page: int
    label: str
    title: str
    text: str
    crop: str = ""  # served image for tables and figures

    def embed_text(self) -> str:
        """What gets embedded: the section and title give short chunks context."""
        return f"{self.section}\n{self.title}\n{self.text}".strip()

    def to_dict(self) -> dict:
        return asdict(self)


def tokens(text: str) -> int:
    return round(len(text.split()) * 1.3)


def table_rows_as_sentences(markdown: str) -> str:
    """'| Kernel SVM | low | yes | slow |' -> 'Kernel SVM: Interpretability low; ...'.

    The Markdown keeps rows and columns together for the LLM; the sentences give
    the embedding and keyword search one self-contained line per row.
    """
    rows = [r.strip().strip("|").split("|") for r in markdown.splitlines()]
    rows = [[c.strip() for c in r] for r in rows if r and not set("".join(r)) <= set("-: ")]
    if len(rows) < 2:
        return ""
    header, body = rows[0], rows[1:]
    out = []
    for r in body:
        cells = [f"{h or 'value'} {c}" for h, c in zip(header[1:], r[1:]) if c]
        out.append(f"{r[0]}: " + "; ".join(cells) + ".")
    return "\n".join(out)


def build_chunks(book: Book, figures_json: Path | None = None, crops_url: str = "/crops") -> list[Chunk]:
    chunks: list[Chunk] = []
    descriptions = {}
    if figures_json and figures_json.exists():
        descriptions = {f["label"]: f for f in json.loads(figures_json.read_text())}

    # ---- prose
    def add(kind: str, paras: list[Paragraph], label: str = "", title: str = ""):
        text = "\n\n".join(p.text for p in paras)
        chunks.append(Chunk(
            id=f"c{len(chunks):03d}", type=kind, section=paras[0].section,
            page=paras[0].page, label=label, title=title, text=text,
        ))

    buf: list[Paragraph] = []

    def flush():
        if buf:
            add("text", buf)
            buf.clear()

    for p in book.paragraphs:
        if p.kind in ("definition", "worked_example", "formula"):
            flush()
            if p.kind == "worked_example":
                title = p.lines[0]  # "Worked Example: Reading a fitted model"
            elif p.kind == "definition":
                m = re.match(r"Definition [\w.]+ \([^)]*\)", p.text)
                title = m.group(0) if m else p.text[:60]
            else:
                title = p.label
            kind = "formula" if p.kind == "formula" else "text"
            add(kind, [p], label=p.label, title=title.strip())
            continue
        # one page per chunk, so the cited page is exact
        if buf and (buf[0].section != p.section or buf[0].page != p.page
                    or tokens(" ".join(b.text for b in buf)) + tokens(p.text) > MAX_TOKENS):
            flush()
        buf.append(p)
    flush()

    # ---- tables
    for t in book.tables:
        rows = table_rows_as_sentences(t.markdown)
        text = f"{t.caption}\n\n{t.markdown}" + (f"\n\nRow by row:\n{rows}" if rows else "")
        chunks.append(Chunk(
            id=f"c{len(chunks):03d}", type="table", section=t.section, page=t.page,
            label=t.label, title=t.caption, text=text,
            crop=f"{crops_url}/{t.label.replace(' ', '_')}.png",
        ))

    # ---- figures
    for f in book.figures:
        d = descriptions.get(f.label, {})
        parts = [f.caption]
        if d.get("description"):
            parts.append("What the figure shows: " + d["description"])
        if f.inner_text:
            parts.append("Text printed inside the figure: " + f.inner_text)
        chunks.append(Chunk(
            id=f"c{len(chunks):03d}", type="figure", section=f.section, page=f.page,
            label=f.label, title=f.caption, text="\n\n".join(parts),
            crop=f"{crops_url}/{f.label.replace(' ', '_')}.png",
        ))
    return chunks
