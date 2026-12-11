# Architecture

## PDF → chunks (once, at ingest)

```
Machine_Learning_Essentials.pdf
        │  PyMuPDF: text lines with font size, position, bold
        ▼
app/extract.py ──────────────────────────────────────────────────────────┐
  • drop cover, table of contents, running headers, page numbers,        │
    and chapter exercises                                                │
  • 14.3pt bold line  → section heading ("7.1 Decision Trees")           │
  • "Table X.Y.Z."    → page.find_tables() → wrapped rows re-joined      │
                         → Markdown (Table 5.3.1 written by hand)         │
  • "Figure X.Y.Z."   → bbox = drawings between body text and caption    │
                         + the text labels printed inside the figure      │
  • "(2.2.1)" tag     → equation, replaced by a hand-checked linear form │
  • bold lead word / gap → paragraph; "Definition", "Worked Example"     │
                         marked as boxes                                  │
        │                                                                │
        ▼                                     scripts/build_assets.py ◄──┘
app/chunking.py                                 • crop each table/figure → data/crops/*.png
  • 1 chunk per table (caption + Markdown        • vision model describes each figure
    + one sentence per row)                        → data/figures.json (checked against
  • 1 chunk per figure (caption + description        the crops, committed, so no
    + labels inside the figure)  ◄──────────────     vision model is needed to run)
  • 1 chunk per definition, worked example, equation
  • other prose packed by section and page, ≤ 400 tokens, never split mid-paragraph
  • every chunk: section, PDF page, type, label
        │
        ▼
app/ingest.py ── OpenRouter embeddings (nemotron-3.5-embed-8b:free) ──► Postgres + pgvector
                                                                        chunks(embedding vector(N),
                                                                               tsv tsvector)
                                                                        meta(embed_model, embed_dim)
```

## Question → answer (every request)

```
POST /ask  or  POST /ask/stream   {"question": "..."}
        │  validate: 1–1000 characters after trimming, else 422
        ▼
embed question ──► hybrid search in one SQL query (app/store.py)
                     vector: cosine distance, top 20
                     keyword: Postgres full-text, words OR-ed, top 20
                     fused with reciprocal rank fusion → top 6
                     + any "Table/Figure X.Y.Z" named in the question
        │
        ├── best cosine similarity < MIN_SIMILARITY ──► "I don't know", sources [] (no LLM call)
        ▼
one LLM call (app/answer.py), excerpts numbered [1]..[6]
  model writes:   {"answerable", "used", "premise_false", "calculation"}   ← line 1, JSON
                  ---
                  answer text with {{RESULT}} where the number goes
                  ({{RESULT1}}, {{RESULT2}} … when it needs several numbers)
        │
        ├── header missing/broken, 429, timeout ──► next model in LLM_FALLBACKS ──► all fail: 503
        ├── answerable = false ──► fixed "I don't know" text, sources []
        ├── calculation ──► app/calc.py evaluates the expression (AST whitelist: numbers,
        │                   variables, + − × ÷ ^, exp/log/sqrt) → replaces {{RESULT}},
        │                   appends "Working: 40 + 2.1 × 70 − 1.5 × 5 = 179.5 → $179,500"
        ▼
sources = only the excerpts the model listed in "used"
/ask:         {"answer": "...", "sources": [{"section", "page", "type", "label"}]}
/ask/stream:  SSE  event: sources → event: token … → event: done   (or event: error)
```

## Files

| File | Job |
| --- | --- |
| `app/extract.py` | PDF → paragraphs, tables, figures (no network) |
| `app/chunking.py` | paragraphs/tables/figures → chunks |
| `app/openrouter.py` | chat streaming with fallbacks, embeddings, image description |
| `app/store.py` | pgvector schema, insert, hybrid search |
| `app/ingest.py` | builds the index; `--dry` prints chunks without any API |
| `app/calc.py` | safe arithmetic evaluator |
| `app/answer.py` | prompt, header parsing, calculation, sources, streaming |
| `app/api.py` | FastAPI routes and error handling |
| `app/static/index.html` | web page (streams answers, shows table/figure crops) |
| `scripts/build_assets.py` | crops + figure descriptions |
| `scripts/eval.py` | runs `tests/questions.yaml` and scores the answers |
