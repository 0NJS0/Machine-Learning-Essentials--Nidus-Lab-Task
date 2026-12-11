# Machine Learning Essentials: PDF chatbot

A FastAPI service that answers questions about `Machine_Learning_Essentials.pdf` using only that book. It reads the text, the tables, the figures and the formulas; does any arithmetic in Python; and says "I don't know" when the book has no answer.

All models are free models on [OpenRouter](https://openrouter.ai), so the project needs no paid API:

| Job | Model |
| --- | --- |
| Answering questions | `nvidia/nemotron-3.5-super-vl:free` |
| Fallback when the first model fails | `google/gemma-4-31b-it:free` |
| Embeddings for search | `nvidia/nemotron-3.5-embed-8b:free` |

The figure descriptions are saved in `data/figures.json`, so running the app needs no vision model. Why these models were chosen is under "Models" below.

How the pieces fit together is in [ARCHITECTURE.md](ARCHITECTURE.md). Test results are in [TEST_REPORT.md](TEST_REPORT.md), and how AI was used is in [AI_USAGE.md](AI_USAGE.md).

## How it works

```mermaid
flowchart LR
    subgraph ingest["Once, at ingest"]
        PDF["Machine_Learning_Essentials.pdf"] --> EX["Extract with PyMuPDF<br/>text · 15 tables · 18 figures · equations"]
        FIG["data/figures.json<br/>saved figure descriptions"] --> CH
        EX --> CH["Chunk<br/>1 per table, figure, definition,<br/>worked example, equation;<br/>prose ≤ 400 tokens, one page"]
        CH --> EMB["Embed<br/>nemotron-3.5-embed-8b"]
        EMB --> DB[("Postgres + pgvector<br/>197 chunks")]
    end
    subgraph ask["Every question"]
        Q["POST /ask"] --> S["Hybrid search<br/>vector + full-text, top 6"]
        DB --> S
        S -->|best similarity below 0.30| IDK["I don't know<br/>(no LLM call)"]
        S --> LLM["LLM: nemotron-3.5-super-vl<br/>JSON header + answer"]
        LLM -->|answerable = false| IDK
        LLM --> CALC["Python evaluates any formula<br/>and shows the working"]
        CALC --> A["answer + sources<br/>(section, page, type, label)"]
    end
```

The full diagram, with every step and file, is in [ARCHITECTURE.md](ARCHITECTURE.md).

## Screenshots

Taken from the homelab deployment.

**Table question.** The answer comes from Table A.1.1, and the table is shown under it:

![Table question: which algorithms are slow to scale to big data](docs/screenshots/table.png)

**Figure question.** The model follows the loan decision tree in Figure 7.1.1 branch by branch:

![Figure question: loan decision tree](docs/screenshots/figure.png)

**Calculation.** The LLM picks the book's formula; Python does the arithmetic and shows the working:

![Calculation question: house price](docs/screenshots/calculation.png)

**Not in the book.** The question is refused before any LLM call:

![Question not in the book](docs/screenshots/not-in-book.png)

## Prerequisites

You need **one** of these two setups.

**A. Docker (recommended)**
- Docker Engine 24+ with the Compose plugin (`docker compose version` works)

**B. Local Python**
- Python 3.12 and [uv](https://docs.astral.sh/uv/)
- PostgreSQL 15+ with the [pgvector](https://github.com/pgvector/pgvector) extension available. The ingest step runs `CREATE EXTENSION IF NOT EXISTS vector`, which needs a superuser the first time. If your user is not a superuser, run that line once yourself as one.

**Both setups need**
- An OpenRouter API key: <https://openrouter.ai/keys>. The default models are free (`:free`) and need no credit, but free models have daily request limits; see "Known limits" below.

## Run it

### A. Docker

```bash
cp .env.example .env          # then put your key in OPENROUTER_API_KEY
docker compose up --build
```

The first start builds the index (about a minute: it embeds ~197 chunks). Later starts reuse it. Then open <http://localhost:8000>, or call the API:

```bash
curl -s localhost:8000/ask -H 'Content-Type: application/json' \
  -d '{"question": "Which algorithms are slow to scale to big data?"}'
```

### B. Local Python

```bash
cp .env.example .env          # set OPENROUTER_API_KEY and DATABASE_URL
uv sync
uv run python -m app.ingest   # build the index (also runs automatically on first start)
uv run uvicorn app.api:app --port 8000
```

### Configuration

All settings are environment variables (see `.env.example`):

| Variable | Default | Meaning |
| --- | --- | --- |
| `OPENROUTER_API_KEY` | (required) | OpenRouter key |
| `DATABASE_URL` | `postgresql://niduslab:niduslab@localhost:5432/niduslab` | Postgres with pgvector |
| `LLM_MODEL` | `nvidia/nemotron-3.5-super-vl:free` | answering model |
| `LLM_FALLBACKS` | `google/gemma-4-31b-it:free` | tried in order if the main model fails |
| `VISION_MODEL` | `google/gemma-4-31b-it:free` | only for `scripts/build_assets.py --describe` |
| `EMBED_MODEL` | `nvidia/nemotron-3.5-embed-8b:free` | embeddings; changing it needs a re-ingest |
| `TOP_K` | `6` | excerpts sent to the LLM |
| `MIN_SIMILARITY` | `0.30` | below this, answer "I don't know" without calling the LLM |
| `AUTO_INGEST` | `true` | build the index on startup if the database is empty |

## Where it runs

I host the app on my homelab server with Docker. The app container is built from this repo's `Dockerfile` and connects to the Postgres and pgvector server that already runs on the same machine, so it reuses the index built there:

```bash
docker build -t niduslab-chatbot .
docker run -d --name niduslab-chatbot --restart unless-stopped \
  --env-file .env -p 8010:8000 niduslab-chatbot
```

`DATABASE_URL` in `.env` points at that Postgres server, and `--restart unless-stopped` brings the app back after a reboot. Port 8000 was already in use on the server, so the app is published on 8010. It is reachable only from my home network and over Tailscale, because the API has no login. The demo video was recorded from this deployment.

To try it yourself, use `docker compose up --build` from "Run it" above: Compose starts its own Postgres with pgvector, so it needs nothing else.

## API

`POST /ask`, exactly the format in the task:

```json
{"question": "Loan tree: income above 40k, debt ratio 0.5. Approve?"}
```
```json
{"answer": "No, reject. ...",
 "sources": [{"section": "7.1 Decision Trees", "page": 33, "type": "figure", "label": "Figure 7.1.1"}]}
```

- `page` is the PDF page (1–48), not the number printed on the page. Printed numbers are 4 lower.
- When the book has no answer, `sources` is `[]`.

`POST /ask/stream` takes the same body and returns server-sent events: `sources`, then `token` events, then `done` with the full answer (or `error`). The web page at `/` uses it, and shows the cropped image of any table or figure listed in the sources next to the answer.

| Problem | Response |
| --- | --- |
| empty / whitespace-only / over 1000 characters / missing `question` | `422` |
| every configured LLM rate-limited, timing out, or breaking the format | `503 {"detail": "LLM unavailable, try again"}` |
| database unreachable | `503 {"detail": "search index unavailable, try again"}` |
| PDF missing or unreadable | ingest stops with `ingest failed: ...`; the API will not start on an empty index |

## Main choices

### Extraction and tables

PyMuPDF reads every text line with its font size, position and weight. The book uses font size consistently, which makes this reliable: section headings are 14.3pt bold, body text is about 10pt, and captions and table cells are 9pt or smaller. Running headers, page numbers, the table of contents and the chapter exercises are dropped.

Tables come from PyMuPDF's `page.find_tables()`. A cell that wraps onto a second line comes out as an extra row, so `clean_table()` folds those rows back into the row above. The 2×2 confusion matrix (Table 5.3.1) has a merged header that the table finder cannot read, so it is written by hand.

Each table becomes one chunk: its caption, the table as Markdown, and one sentence per row ("Sets weights exactly to zero: Ordinary least squares no; Ridge no; Lasso yes."). The Markdown gives the LLM the rows and columns intact. The row sentences give search something to match when a question asks about a single row.

### Figures

The 18 figures are vector drawings, not embedded images, so there is no image file to pull out. Each figure is found from its caption instead: the figure is the block of drawings between the last line of body text and the "Figure X.Y.Z." caption. `scripts/build_assets.py` crops that block to a PNG in `data/crops/`.

A figure chunk holds three things: the caption, the text printed inside the figure (axis labels, and node text such as "Debt ratio above 0.45?"), and a written description of the figure. The descriptions live in `data/figures.json` and are committed, so the app does not need a vision model at runtime. `scripts/build_assets.py --describe` can regenerate them by sending each crop to the vision model set in `VISION_MODEL`.

The committed file does not record which model wrote the first drafts. Claude Code then checked all 18 descriptions against the crops and fixed 11 of them, mostly values read off plots: peaks, endpoints, loss values, the early-stopping epoch and axis ticks. Four were wrong about the picture itself: the gradient-descent path in Figure 2.3.1 ran backwards, the centroid positions in Figure 9.1.1 were wrong, the PC2 arrow in Figure 9.3.1 pointed the wrong way, and Figure 6.1.1 had "many" isolated pockets where the plot shows a few. All 18 entries are still marked `"reviewed": false`, because no person has signed them off. All 6 figure questions in the test set pass.

### Chunking

Tables, figures, definitions, worked examples and numbered equations each get a chunk of their own, so none of them is ever cut in half. The four numbered equations are stored in a hand-checked linear form, because the PDF lays fractions out in two dimensions and the extracted text is scrambled.

The rest of the prose is packed paragraph by paragraph, up to 400 tokens, with no overlap. A chunk never crosses a section or a page, so the page in each source is exact. A paragraph that a page break cuts in two is joined back together and cited at the page where it starts. The 400-token cap fits this book: a definition plus its explanation usually comes to under 400 tokens, and most prose chunks are much shorter (median about 70 tokens). The index has 197 chunks.

Exercises are left out. They are questions without answers, and search would return them as if they were evidence.

### Search

Embeddings come from `nvidia/nemotron-3.5-embed-8b:free` (4096 dimensions) and are stored in Postgres with pgvector. The ingest step saves the model name and vector size, and the API refuses to start if `EMBED_MODEL` no longer matches the index.

Search is hybrid, in one SQL query: pgvector cosine similarity and Postgres full-text search each return their top 20, and reciprocal rank fusion merges them into the top 6. Full-text search catches exact terms that embeddings blur, such as "lasso" or "Table 3.5.1". A table or figure named in the question is always added.

There is no approximate-nearest-neighbour index. With 197 rows an exact scan is fast, and pgvector's HNSW index does not support vectors wider than 2000 dimensions.

### Maths

The LLM never writes a computed number. For a calculation it returns the book's formula as an expression with variable names (for example `40 + 2.1*area - 1.5*age`), the values from the question, and a `{{RESULT}}` placeholder in its answer. `app/calc.py` evaluates the expression by walking its Python syntax tree. Only numbers, the given variable names, `+ - * / ^`, brackets and a few functions (`exp`, `log`, `sqrt`, `min`, `max` and others) are allowed. The result replaces the placeholder, and a "Working" line under the answer shows the formula with the numbers filled in. A question that needs several numbers, such as precision and recall, gets one calculation per number (`{{RESULT1}}`, `{{RESULT2}}`).

### Saying "I don't know"

There are two checks. Before the LLM is called, if no excerpt has a cosine similarity of at least `MIN_SIMILARITY`, the answer is a fixed "I don't know" and the LLM is skipped. After the LLM answers, its JSON header must say `"answerable": true`. If it says `false`, the model's text is thrown away and the same fixed answer is returned, so general knowledge cannot leak into the answer. For a question built on a false premise, the header sets `"premise_false"` and the answer says what the book says instead.

`MIN_SIMILARITY` is 0.30. Across the 28 test questions, the lowest in-book similarity was 0.412 and the highest out-of-book similarity was 0.373. A threshold of 0.30 stops four of the five out-of-book questions before the LLM is called. It also leaves a margin of 0.11 below the weakest in-book question, so a reworded question about the book is not refused. The fifth out-of-book question (0.373, ResNet batch size) reaches the LLM, which marks it unanswerable. Raising the threshold to about 0.39 would stop it too, but would leave only 0.02 of margin.

### Models

The answering model is `nvidia/nemotron-3.5-super-vl:free`, with `google/gemma-4-31b-it:free` as the fallback. Gemma was the first default, but on free OpenRouter it returned "429 Too Many Requests" on nearly every call, so Nemotron ended up writing almost every answer anyway. With Nemotron as the main model the test set scored 28 of 28 in the final run and 27 of 28 in the run before. Gemma on its own could not be scored: 24 of its 28 calls were rate-limited. Details are in [TEST_REPORT.md](TEST_REPORT.md).

## Testing

```bash
uv run pytest                                   # 46 unit tests, no key or database needed
uv run python -m scripts.eval                   # 28 book questions against the live pipeline
uv run python -m scripts.eval --model google/gemma-4-31b-it:free
uv run python -m scripts.eval --similarity      # retrieval scores, to tune MIN_SIMILARITY
```

`scripts.eval` writes `eval_results/<model>.md` with every answer for hand review.

## Known limits

- Free OpenRouter models have daily request limits and often return 429. Gemma was rate-limited on 24 of 28 calls in one test run. The app moves to the fallback model and returns 503 when every model fails, and a full test run can use up a day's quota.
- Answers vary from run to run. TB2 ("Does ridge regression set weights to exactly zero?") passed, failed, then passed again over three runs: the answer was always "No", but in the failing run it did not say that lasso is the method that does.
- A calculation's units depend on the LLM filling in the `scale` and `prefix` fields. The house-price question sometimes comes back as "179.5 thousand dollars" in place of "$179,500"; the number is right either way.
- Table and figure detection is tuned to this book's layout: its font sizes and its "Table X.Y.Z." caption style. Another PDF would need those rules checked.
- Facts that appear only inside a figure are only as good as its description. The descriptions were checked by Claude Code against the crops, and 11 of 18 needed fixes, but no person has signed them off yet.
- Each question is answered on its own; there is no chat history.
