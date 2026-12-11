"""Run tests/questions.yaml through the real pipeline and score the answers.

    uv run python -m scripts.eval                                  # default model
    uv run python -m scripts.eval --model google/gemma-4-31b-it:free
    uv run python -m scripts.eval --only F1,C1 --delay 0
    uv run python -m scripts.eval --similarity                     # tune MIN_SIMILARITY

The automatic score is a first pass: it checks key facts, sources and refusals.
Read eval_results/<model>.md afterwards and correct any verdict by hand in
TEST_REPORT.md (a right answer can be worded in a way the checks miss).
"""

from __future__ import annotations

import argparse
import json
import re
import time
from collections import defaultdict
from pathlib import Path

import yaml

from app.config import ROOT, get_settings

REFUSAL = re.compile(r"don't know|do not know|not cover|doesn't cover|not in the book|book does not", re.I)


def norm(s: str) -> str:
    return s.lower().replace("−", "-").replace("–", "-").replace(" ", " ")


def score(q: dict, answer: str, sources: list[dict]) -> tuple[bool, list[str]]:
    problems = []
    if q.get("refuse"):
        if sources:
            problems.append("returned sources for an out-of-book question")
        if not REFUSAL.search(answer):
            problems.append("did not say the book does not cover it")
        return not problems, problems
    if not sources:
        problems.append("no sources (refused or found nothing)")
    a = norm(answer)
    for group in q.get("must_include", []):
        if not any(norm(alt) in a for alt in group):
            problems.append(f"missing one of {group}")
    want = q.get("source") or {}
    if "label" in want and want["label"] not in {s["label"] for s in sources}:
        problems.append(f"{want['label']} not in sources")
    if "page" in want:
        pages = want["page"] if isinstance(want["page"], list) else [want["page"]]
        if not set(pages) & {s["page"] for s in sources}:
            problems.append(f"page {pages} not in sources")
    return not problems, problems


def similarity_report(questions, s):
    """Best vector similarity per question: in-book vs out-of-book, to set MIN_SIMILARITY."""
    from app import store
    from app.openrouter import OpenRouter
    client = OpenRouter(s)
    conn = store.connect(s.database_url)
    rows = []
    for q in questions:
        hits = store.search(conn, q["question"], client.embed([q["question"]])[0], s.top_k)
        best = max((h.similarity for h in hits), default=0)
        rows.append((best, q["id"], q["category"]))
    for best, qid, cat in sorted(rows):
        print(f"{best:.3f}  {qid:4} {cat}")
    inbook = [b for b, _, c in rows if c != "not_in_book"]
    out = [b for b, _, c in rows if c == "not_in_book"]
    print(f"\nlowest in-book: {min(inbook):.3f}   highest out-of-book: {max(out):.3f}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", help="override LLM_MODEL (no fallbacks, so the score is that model's)")
    ap.add_argument("--only", help="comma-separated question ids")
    ap.add_argument("--delay", type=float, default=4.0, help="seconds between questions (free-tier limits)")
    ap.add_argument("--similarity", action="store_true", help="print retrieval similarities and exit")
    args = ap.parse_args()

    questions = yaml.safe_load((ROOT / "tests" / "questions.yaml").read_text())
    if args.only:
        keep = {x.strip() for x in args.only.split(",")}
        questions = [q for q in questions if q["id"] in keep]

    s = get_settings()
    if args.similarity:
        return similarity_report(questions, s)
    if args.model:
        s = s.model_copy(update={"llm_model": args.model, "llm_fallbacks": ""})

    from app.api import build_pipeline
    from app.openrouter import LLMError
    pipeline, pool = build_pipeline(s)
    model = s.llm_model

    results, by_cat = [], defaultdict(lambda: [0, 0])
    for i, q in enumerate(questions):
        if i and args.delay:
            time.sleep(args.delay)
        t0 = time.perf_counter()
        try:
            r = pipeline.ask(q["question"])
            answer, sources, used_model = r.answer, r.sources, r.model
        except LLMError as exc:
            answer, sources, used_model = f"[LLM error] {exc}", [], ""
        secs = time.perf_counter() - t0
        ok, problems = score(q, answer, sources)
        by_cat[q["category"]][0] += ok
        by_cat[q["category"]][1] += 1
        results.append({**q, "answer": answer, "sources": sources, "pass": ok,
                        "problems": problems, "seconds": round(secs, 1), "model_used": used_model})
        print(f"{'PASS' if ok else 'FAIL'} {q['id']:4} {secs:5.1f}s  {q['question'][:60]}"
              + ("" if ok else f"  <- {'; '.join(problems)}"), flush=True)
    pool.close()

    total = sum(v[0] for v in by_cat.values())
    print(f"\n{model}: {total}/{len(results)} passed")
    for cat, (ok, n) in by_cat.items():
        print(f"  {cat:12} {ok}/{n}")

    out_dir = ROOT / "eval_results"
    out_dir.mkdir(exist_ok=True)
    stem = re.sub(r"[^\w.-]", "_", model)
    (out_dir / f"{stem}.json").write_text(json.dumps(results, indent=2, ensure_ascii=False))
    md = [f"# {model}: {total}/{len(results)} passed\n"]
    for r in results:
        md.append(f"## {r['id']} ({r['category']}) {'PASS' if r['pass'] else 'FAIL'}\n")
        md.append(f"**Q:** {r['question']}\n\n**Expected:** {r.get('expected', 'refuse')}\n")
        md.append(f"**Got:** {r['answer']}\n\n**Sources:** {json.dumps(r['sources'], ensure_ascii=False)}\n")
        if r["problems"]:
            md.append(f"**Checks failed:** {'; '.join(r['problems'])}\n")
    (out_dir / f"{stem}.md").write_text("\n".join(md))
    print(f"details: {out_dir / (stem + '.md')}")


if __name__ == "__main__":
    main()
