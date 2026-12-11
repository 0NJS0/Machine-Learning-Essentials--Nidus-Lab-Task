# How I used AI

## Tools

- **Claude Code (Claude Opus 5.5)** was the only AI tool I used to build the project. I used it for design review, for writing most of the code and tests, for running and debugging the evaluation, and for drafting the README, TEST_REPORT and this file.
- **Models inside the app.** I started with a model hosted locally on my homelab, then moved to free models on OpenRouter. The app now answers with `nvidia/nemotron-3.5-super-vl:free`, falls back to `google/gemma-4-31b-it:free`, and makes embeddings with `nvidia/nemotron-3.5-embed-8b:free`.
- **Figure descriptions.** `data/figures.json` does not record which model wrote the first drafts of the 18 descriptions. Claude Code later checked every description against its cropped image and fixed 11 of them. I have not signed them off yet, so they are still marked `"reviewed": false`.

## How the work was split

- **Design.** I described the task, and Claude Code questioned the plan in rounds. I made each decision: free models in place of paid ones, Postgres with pgvector on my homelab plus Docker Compose for reviewers, which bonus items to build, and the test plan.
- **Mostly written by AI.** The application code (`app/*.py`), the scripts (`scripts/*.py`), the unit tests and test questions, the web page (`app/static/index.html`), the Docker files and ARCHITECTURE.md. Claude Code also drafted README.md, TEST_REPORT.md and this file from the evaluation results.
- **Done by me.** I set up the Postgres and pgvector server on my homelab, chose the models, and decided to make Nemotron the main model after the test runs showed Gemma being rate-limited on almost every call.

## An AI idea I did not accept

The plan suggested a paid Gemini model and a local vector index such as FAISS. I did not use paid models, and I did not use Gemini or Groq. I first ran a model on my own homelab and later moved to OpenRouter's free models, which need no credit. In place of a local index file, I kept the vectors in Postgres with pgvector on my homelab server. That kept one database for the vectors, the chunk text and Postgres's full-text search, and that is what makes the hybrid search possible as a single SQL query.

## A mistake the AI made, and how I found it

The AI designed the answer format so that the LLM writes the formula and Python does the arithmetic. It gave the format room for only one computed number (`{{RESULT}}`) and never told the model what counts as a valid expression. It showed up when Claude Code ran the full evaluation against my homelab database at my request. Two calculation questions came back with "[calculation failed]" in the answer. For the gradient-descent question, the model had sent the formula in words ("old weights − learning rate × gradient"). For the precision-and-recall question it needed two numbers and packed both formulas into one string. After the fix, the prompt allows only numbers and variable names, and the model can send several calculations. Both questions now pass. The same evaluation also showed that some answers cited the wrong page, which is mistake 2 in TEST_REPORT.md.
