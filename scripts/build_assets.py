"""One-off: crop every table and figure to PNG and draft figures.json.

    uv run python -m scripts.build_assets            # crops + figures.json (no API calls)
    uv run python -m scripts.build_assets --describe # also ask the vision model

data/figures.json is meant to be corrected by hand afterwards. Re-running keeps
any description or bbox already in the file unless --force is given, so hand
edits survive. A figure's crop is re-rendered from the bbox in the file, so a
corrected bbox gives a corrected crop.
"""

from __future__ import annotations

import argparse
import json

import pymupdf

from app.config import get_settings
from app.extract import read_book

ZOOM = 3  # 216 dpi: small axis labels stay legible for the vision model

PROMPT = """This image is {label} from a machine-learning textbook.
Caption: "{caption}"
Text labels found inside the figure: {inner}

Describe the figure so that someone who cannot see it could answer questions about it.
- State every fact the figure shows: axis names and ranges, curve or series names,
  values at marked points, where curves cross or peak, legend entries, annotations.
- For diagrams (trees, networks, flowcharts) list every node and every edge with its
  label, e.g. "Root: 'Income above 40k?'. 'no' branch -> ...".
- Only describe what is drawn. Do not add textbook knowledge that is not in the image.
Write plain prose and lists, no preamble."""


def render(page: pymupdf.Page, bbox, path):
    pix = page.get_pixmap(matrix=pymupdf.Matrix(ZOOM, ZOOM), clip=pymupdf.Rect(bbox))
    pix.save(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--describe", action="store_true", help="call the vision model")
    ap.add_argument("--force", action="store_true", help="overwrite existing descriptions")
    ap.add_argument("--only", help="comma-separated labels, e.g. 'Figure 7.1.1'")
    args = ap.parse_args()

    s = get_settings()
    crops = s.data_dir / "crops"
    crops.mkdir(parents=True, exist_ok=True)
    fig_path = s.data_dir / "figures.json"
    existing = {f["label"]: f for f in json.loads(fig_path.read_text())} if fig_path.exists() else {}

    book = read_book(s.pdf_path)
    doc = pymupdf.open(s.pdf_path)
    only = {x.strip() for x in args.only.split(",")} if args.only else None

    for t in book.tables:
        render(doc[t.page - 1], t.bbox, crops / f"{t.label.replace(' ', '_')}.png")

    client = None
    if args.describe:
        from app.openrouter import OpenRouter
        client = OpenRouter(s)

    out = []
    for f in book.figures:
        old = existing.get(f.label, {})
        bbox = old.get("bbox") or [round(x, 1) for x in f.bbox]
        png = crops / f"{f.label.replace(' ', '_')}.png"
        render(doc[f.page - 1], bbox, png)
        entry = {
            "label": f.label,
            "page": f.page,
            "section": f.section,
            "caption": f.caption,
            "bbox": bbox,
            "inner_text": f.inner_text,
            "description": old.get("description", ""),
            "described_by": old.get("described_by", ""),
            "reviewed": old.get("reviewed", False),
        }
        wanted = only is None or f.label in only
        if client and wanted and (args.force or not entry["description"]):
            print(f"describing {f.label} ...", flush=True)
            entry["description"] = client.describe_image(
                png.read_bytes(),
                PROMPT.format(label=f.label, caption=f.caption, inner=f.inner_text or "none"),
            ).strip()
            entry["described_by"] = client.last_model
            entry["reviewed"] = False
        out.append(entry)

    fig_path.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    todo = [e["label"] for e in out if not e["description"]]
    print(f"wrote {len(out)} figures, {len(book.tables)} table crops to {s.data_dir}")
    if todo:
        print("no description yet:", ", ".join(todo))


if __name__ == "__main__":
    main()
