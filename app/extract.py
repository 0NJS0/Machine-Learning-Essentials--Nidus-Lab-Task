"""Read the book PDF into paragraphs, tables and figures.

Everything here is pure PDF parsing: no network, no database. Layout facts this
relies on (checked by hand against Machine_Learning_Essentials.pdf):

* body text is ~10pt; section headings are 14.3pt bold ("3.3 Flexibility ...");
  chapter titles are ~25pt with a ~60pt chapter number above them;
* the running header sits above y=40 and the page number below y=675;
* table cells, figure labels and captions are drawn at <=9pt, except Table 1.2.1
  whose cells are 10pt, so table areas are also excluded by bounding box;
* captions start with a bold "Table X.Y.Z." or "Figure X.Y.Z."; tables have the
  caption above, figures below;
* numbered equations end with a tag such as "(2.2.1)" at the right margin.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import pymupdf

HEADER_Y = 40
FOOTER_Y = 675
BODY_MIN_SIZE = 9.5
PARA_GAP = 15  # vertical gap (pt) that starts a new paragraph

CAPTION_RE = re.compile(r"^(Table|Figure) ([0-9A]+\.\d+\.\d+)\.")
SECTION_RE = re.compile(r"^([0-9A]+\.\d+) (.+)$")
EQ_TAG_RE = re.compile(r"^\(([0-9A]+\.\d+\.\d+)\)$")

# Displayed equations are laid out as 2-D fractions, which come out of the PDF as
# scrambled lines. There are only four numbered equations, so each is written
# here once in a linear form, checked against the page by eye.
EQUATIONS = {
    "2.2.1": "P(hypothesis | evidence) = P(evidence | hypothesis) × P(hypothesis) / P(evidence)",
    "2.3.1": "new weights = old weights − learning rate × gradient",
    "3.1.1": "predicted value = intercept + weight × feature",
    "4.1.1": "sigmoid(z) = 1 / (1 + e^(−z))",
}


class PDFReadError(RuntimeError):
    """The PDF is missing, unreadable, or not the expected book."""


@dataclass
class Line:
    text: str
    bbox: tuple[float, float, float, float]
    size: float
    bold: bool

    @property
    def y(self) -> float:
        return self.bbox[1]


@dataclass
class Paragraph:
    page: int
    section: str
    lines: list[str] = field(default_factory=list)
    kind: str = "text"  # text | definition | worked_example | formula
    label: str = ""

    @property
    def text(self) -> str:
        return join_lines(self.lines)


@dataclass
class Table:
    label: str
    caption: str
    section: str
    page: int
    bbox: tuple[float, float, float, float]
    markdown: str


@dataclass
class Figure:
    label: str
    caption: str
    section: str
    page: int
    bbox: tuple[float, float, float, float]
    inner_text: str


@dataclass
class Book:
    paragraphs: list[Paragraph]
    tables: list[Table]
    figures: list[Figure]
    page_count: int


# Line-end hyphens are dropped ("exam-" + "ples"), except after these prefixes,
# where the hyphen belongs to a compound word ("long-" + "term").
KEEP_HYPHEN = ("long", "high", "low", "self", "well", "non", "multi", "semi", "eigen")


def glue(left: str, right: str) -> str:
    """Join two wrapped fragments of one sentence or table cell."""
    if not left:
        return right
    if left.endswith("-") and right[:1].islower():
        word = left[:-1].rsplit(" ", 1)[-1].lower()
        return left + right if word in KEEP_HYPHEN else left[:-1] + right
    if left.endswith("–"):
        return left + right
    return f"{left} {right}"


# Table 5.3.1 is a 2x2 matrix with merged header cells, which no table finder
# reads correctly. Written out by hand from PDF page 25.
TABLE_OVERRIDES = {
    "Table 5.3.1": (
        "| Actual \\ Predicted | Predicted positive | Predicted negative |\n"
        "|---|---|---|\n"
        "| Actual positive | True positive (TP) | False negative (FN) |\n"
        "| Actual negative | False positive (FP) | True negative (TN) |"
    ),
}


def join_lines(lines: list[str]) -> str:
    """Join PDF lines into running text, undoing end-of-line hyphenation."""
    out = ""
    for raw in lines:
        line = raw.strip()
        if not line:
            continue
        out = glue(out, line)
    return out


def open_pdf(path: str | Path) -> pymupdf.Document:
    path = Path(path)
    if not path.is_file():
        raise PDFReadError(f"PDF not found: {path}")
    try:
        doc = pymupdf.open(path)
    except Exception as exc:  # pymupdf raises several types for broken files
        raise PDFReadError(f"Cannot open {path}: {exc}") from exc
    if doc.page_count == 0 or not doc[min(4, doc.page_count - 1)].get_text().strip():
        raise PDFReadError(f"{path} has no extractable text (scanned or empty?)")
    return doc


def page_lines(page: pymupdf.Page) -> list[Line]:
    lines = []
    for block in page.get_text("dict")["blocks"]:
        for ln in block.get("lines", []):
            spans = [s for s in ln["spans"] if s["text"].strip()]
            if not spans:
                continue
            text = "".join(s["text"] for s in ln["spans"]).strip()
            lines.append(
                Line(
                    text=text,
                    bbox=tuple(ln["bbox"]),
                    size=spans[0]["size"],
                    bold="Bold" in spans[0]["font"],
                )
            )
    lines.sort(key=lambda l: (round(l.y), l.bbox[0]))
    # headings like "6.1 k-Nearest Neighbours" arrive as two lines on one baseline
    merged: list[Line] = []
    for ln in lines:
        prev = merged[-1] if merged else None
        if prev and ln.size > 13 and abs(prev.size - ln.size) < 0.5 and abs(prev.y - ln.y) < 2:
            prev.text = f"{prev.text} {ln.text}"
            prev.bbox = (prev.bbox[0], prev.bbox[1], ln.bbox[2], max(prev.bbox[3], ln.bbox[3]))
        else:
            merged.append(ln)
    return merged


def inside(bbox, region, pad: float = 2) -> bool:
    x0, y0, x1, y1 = bbox
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    return region[0] - pad <= cx <= region[2] + pad and region[1] - pad <= cy <= region[3] + pad


def caption_text(lines: list[Line], start: Line) -> str:
    """The caption line plus the lines that wrap below it (same small font)."""
    out = [start.text]
    prev_y = start.y
    for ln in lines:
        if ln.y <= start.y or ln is start:
            continue
        if ln.y - prev_y > 14 or ln.size > BODY_MIN_SIZE or ln.bold:
            break
        if abs(ln.bbox[0] - start.bbox[0]) < 40:
            out.append(ln.text)
            prev_y = ln.y
    return join_lines(out)


# ---------------------------------------------------------------- tables

def clean_table(rows: list[list[str | None]]) -> list[list[str]]:
    """Repair the two ways PyMuPDF splits this book's tables.

    1. A header word set in its own column ("Scales" | "to") leaves a column
       that is empty in every body row: fold it into its left neighbour.
    2. A cell that wraps onto a second line becomes an extra row whose first
       cell is empty, or which follows a row ending in a hyphen: fold it into
       the row above.
    """
    grid = [[(c or "").replace("<br>", " ").replace("\n", " ").strip() for c in r] for r in rows]
    if not grid:
        return grid

    # 1. fold near-empty columns (content only in the first two rows) leftwards
    col = 1
    while col < len(grid[0]):
        body = [r[col] for r in grid[2:]]
        if grid[2:] and not any(body):
            for r in grid:
                r[col - 1] = f"{r[col - 1]} {r[col]}".strip()
                del r[col]
        else:
            col += 1

    # 2. fold continuation rows upwards
    merged: list[list[str]] = []
    for r in grid:
        hyphen = merged and any(c.endswith("-") for c in merged[-1])
        if merged and (not r[0] or hyphen):
            prev = merged[-1]
            for i, cell in enumerate(r):
                if cell:
                    prev[i] = glue(prev[i], cell)
        else:
            merged.append(r)
    return merged


def to_markdown(grid: list[list[str]]) -> str:
    if not grid:
        return ""
    header = [c or " " for c in grid[0]]
    header = [" " if re.fullmatch(r"Col\d+", c) else c for c in header]
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    for r in grid[1:]:
        lines.append("| " + " | ".join(c.replace("|", "/") for c in r) + " |")
    return "\n".join(lines)


# ---------------------------------------------------------------- figures

def figure_region(page: pymupdf.Page, lines: list[Line], cap: Line, upper: float) -> tuple:
    """Bounding box of the drawing that sits between `upper` and the caption."""
    rects = []
    for d in page.get_drawings():
        r = d["rect"]
        if r.y0 >= upper - 1 and r.y1 <= cap.y + 1 and r.width < page.rect.width * 0.95:
            rects.append(r)
    for ln in lines:
        if upper <= ln.y < cap.y and ln.size < BODY_MIN_SIZE:
            rects.append(pymupdf.Rect(ln.bbox))
    if not rects:
        return (page.rect.x0 + 40, upper, page.rect.x1 - 40, cap.y)
    box = rects[0]
    for r in rects[1:]:
        box |= r
    return (box.x0 - 4, box.y0 - 4, box.x1 + 4, box.y1 + 4)


# ---------------------------------------------------------------- main pass

def read_book(path: str | Path) -> Book:
    doc = open_pdf(path)
    paragraphs: list[Paragraph] = []
    tables: list[Table] = []
    figures: list[Figure] = []

    section = "Preface"
    chapter_no = ""
    in_exercises = False

    for pno, page in enumerate(doc, start=1):
        lines = page_lines(page)
        if any(". . . ." in l.text for l in lines):  # table of contents
            continue
        if pno == 1:
            continue  # cover page: title and series name only

        # -- tables on this page (skip PyMuPDF's false positives without a caption)
        found = page.find_tables().tables
        captions = [l for l in lines if l.bold and CAPTION_RE.match(l.text)]
        table_caps = [c for c in captions if c.text.startswith("Table")]
        fig_caps = [c for c in captions if c.text.startswith("Figure")]
        excluded: list[tuple] = []

        page_tables = []
        for cap in table_caps:
            below = [t for t in found if t.bbox[1] >= cap.y]
            if not below:
                continue
            t = min(below, key=lambda t: t.bbox[1] - cap.y)
            label = "Table " + CAPTION_RE.match(cap.text).group(2)
            bbox = (min(t.bbox[0], cap.bbox[0]), cap.y, max(t.bbox[2], cap.bbox[2]), t.bbox[3])
            page_tables.append((cap.y, label, caption_text(lines, cap), bbox, t))
            excluded.append(bbox)

        # -- figures: region between the previous body text and the caption
        page_figs = []
        for cap in fig_caps:
            blockers = [l.bbox[3] for l in lines if l.bbox[3] <= cap.y and
                        (l.size >= BODY_MIN_SIZE or (l.bold and CAPTION_RE.match(l.text)))
                        and not any(inside(l.bbox, e) for e in excluded)
                        and l.y > HEADER_Y]
            blockers += [e[3] for e in excluded if e[3] <= cap.y]
            blockers += [c.bbox[3] + 14 for c in fig_caps if c.y < cap.y]  # previous caption
            upper = max(blockers, default=HEADER_Y)
            bbox = figure_region(page, lines, cap, upper)
            cap_end = caption_text(lines, cap)
            inner = [l.text for l in lines if inside(l.bbox, bbox) and l is not cap]
            label = "Figure " + CAPTION_RE.match(cap.text).group(2)
            page_figs.append((cap.y, label, cap_end, bbox, " · ".join(inner)))
            excluded.append((bbox[0], bbox[1], bbox[2], cap.y + 26))

        # -- body text, walked top to bottom so section tracking stays in order
        events = sorted(
            [(y, "table", rest) for y, *rest in page_tables]
            + [(y, "figure", rest) for y, *rest in page_figs]
        )
        eq_tags = [(l, EQ_TAG_RE.match(l.text).group(1)) for l in lines if EQ_TAG_RE.match(l.text)]

        current: Paragraph | None = None
        prev_y = -100.0

        def flush():
            nonlocal current
            if current and current.lines and not in_exercises:
                paragraphs.append(current)
            current = None

        def emit_events_until(y: float):
            while events and events[0][0] <= y:
                _, kind, rest = events.pop(0)
                if in_exercises:
                    continue
                if kind == "table":
                    label, cap, bbox, t = rest
                    md = TABLE_OVERRIDES.get(label) or to_markdown(clean_table(t.extract()))
                    tables.append(Table(label, cap, section, pno, bbox, md))
                else:
                    label, cap, bbox, inner = rest
                    figures.append(Figure(label, cap, section, pno, bbox, inner))

        for ln in lines:
            if ln.y < HEADER_Y or ln.y > FOOTER_Y:
                continue
            if any(inside(ln.bbox, e) for e in excluded):
                continue
            emit_events_until(ln.y)

            # equation lines: replace the scrambled layout with the clean form
            tag = next((lab for t, lab in eq_tags if abs((t.y + t.bbox[3]) / 2 - (ln.y + ln.bbox[3]) / 2) < 14), None)
            if tag:
                if current is not None and current.kind != "formula":
                    current.kind = "formula"
                    current.label = f"Equation {tag}"
                    current.lines.append(f"[Equation ({tag})] {EQUATIONS.get(tag, ln.text)}")
                prev_y = ln.y
                continue

            if ln.size > 40:  # big chapter number
                chapter_no = ln.text.strip()
                continue
            if ln.size > 20:  # chapter title, may wrap onto two lines
                flush()
                if section.startswith(f"Chapter {chapter_no}:"):
                    section += " " + ln.text
                else:
                    section = f"Chapter {chapter_no}: {ln.text}" if chapter_no else ln.text
                in_exercises = False
                prev_y = ln.y
                continue
            if ln.bold and 13 < ln.size < 16:
                flush()
                in_exercises = ln.text.strip() == "Exercises"
                m = SECTION_RE.match(ln.text)
                if m:
                    section = ln.text.strip()
                prev_y = ln.y
                continue
            if ln.size < BODY_MIN_SIZE and not ln.text.startswith("Worked Example"):
                continue

            starts_new = ln.y - prev_y > PARA_GAP or ln.bold
            if ln.bold and ln.text.startswith("Chapter Summary"):
                flush()
                current = Paragraph(pno, f"Chapter {chapter_no} Summary", kind="text")
            elif starts_new:
                if current and current.kind == "worked_example" and len(current.lines) == 1:
                    pass  # the box title is followed by its body after a gap
                elif current and current.section.endswith("Summary") and ln.text.startswith("•"):
                    pass  # keep the summary bullets together
                else:
                    flush()
                    kind = "text"
                    if ln.text.startswith("Definition"):
                        kind = "definition"
                    elif ln.text.startswith("Worked Example"):
                        kind = "worked_example"
                    current = Paragraph(pno, section, kind=kind)
            if current is None:
                current = Paragraph(pno, section)
            current.lines.append(ln.text)
            prev_y = ln.y
        emit_events_until(10_000)
        flush()

    # A paragraph cut by a page break restarts in lower case on the next page:
    # join it back onto its start, which is the page it is cited at.
    joined: list[Paragraph] = []
    for p in paragraphs:
        # its section label can be stale (a summary bullet cut at the page end), so don't compare it
        prev = joined[-1] if joined else None
        if prev and p.kind == "text" and p.page == prev.page + 1 and p.text[:1].islower():
            prev.lines.extend(p.lines)
        else:
            joined.append(p)
    paragraphs = joined

    # Figures and tables float, so the text flow can be in the next section when
    # one is drawn. Their number says where they belong: Figure 3.4.1 -> 3.4.
    titles = {SECTION_RE.match(p.section).group(1): p.section
              for p in paragraphs if SECTION_RE.match(p.section)}
    for item in [*tables, *figures]:
        key = item.label.split()[1].rsplit(".", 1)[0]
        item.section = titles.get(key, item.section)

    page_count = doc.page_count
    doc.close()
    return Book(paragraphs, tables, figures, page_count)
