"""Unit tests that need no API key and no database."""

import pytest
from fastapi.testclient import TestClient

from app import calc
from app.answer import NOT_IN_BOOK, Pipeline, parse_header, split_safe
from app.chunking import Chunk, table_rows_as_sentences
from app.extract import PDFReadError, clean_table, join_lines, read_book
from app.config import ROOT
from app.openrouter import LLMError
from app.store import Hit

# ------------------------------------------------------------------ calculator

def test_house_price_from_the_book():
    v = calc.evaluate("40 + 2.1*area - 1.5*age", {"area": 70, "age": 5})
    assert v == pytest.approx(179.5)


@pytest.mark.parametrize("expr,expected", [
    ("1/(1+exp(-0))", 0.5),
    ("0.01*0.95 / (0.01*0.95 + 0.99*0.05)", 0.16101694915),
    ("2 × 3 − 1", 5),
    ("10 000 / 4", 2500),
    ("2^3", 8),
])
def test_book_typography_and_functions(expr, expected):
    assert calc.evaluate(expr) == pytest.approx(expected)


@pytest.mark.parametrize("expr", [
    "__import__('os').system('ls')", "open('x')", "a.b", "[1,2]", "x", "1/0",
    "9**9**9", "lambda: 1", "", "1 if 1 else 2",
])
def test_rejects_anything_but_arithmetic(expr):
    with pytest.raises(calc.CalcError):
        calc.evaluate(expr)


def test_working_is_shown_with_values():
    assert calc.substitute("40 + 2.1*area - 1.5*age", {"area": 70, "age": 5}) == "40 + 2.1 × 70 - 1.5 × 5"
    assert calc.fmt(179500.0) == "179,500"
    assert calc.fmt(0.880797) == "0.8808"

# ------------------------------------------------------------------ extraction

def test_table_wrapped_cells_are_merged():
    rows = [["Algorithm", "Scales", "to", "Best"], ["", "big data", "", ""],
            ["Linear / logistic re-", "yes", "", "baselines,"], ["gression", "", "", "many features"]]
    assert clean_table(rows) == [
        ["Algorithm", "Scales to big data", "Best"],
        ["Linear / logistic regression", "yes", "baselines, many features"],
    ]


def test_hyphenation():
    assert join_lines(["exam-", "ples"]) == "examples"
    assert join_lines(["long-", "term"]) == "long-term"


def test_unreadable_pdf(tmp_path):
    bad = tmp_path / "broken.pdf"
    bad.write_bytes(b"not a pdf")
    with pytest.raises(PDFReadError):
        read_book(bad)
    with pytest.raises(PDFReadError):
        read_book(tmp_path / "missing.pdf")


@pytest.fixture(scope="module")
def book():
    return read_book(ROOT / "Machine_Learning_Essentials.pdf")


def test_book_inventory(book):
    assert len(book.tables) == 15
    assert len(book.figures) == 18
    assert {p.label for p in book.paragraphs if p.kind == "formula"} == {
        "Equation 2.2.1", "Equation 2.3.1", "Equation 3.1.1", "Equation 4.1.1"}


def test_mr_x_facts_survive_extraction(book):
    a11 = next(t for t in book.tables if t.label == "Table A.1.1")
    assert a11.page == 47
    assert "| k-nearest neighbours | medium | yes | slow |" in a11.markdown
    assert "| Kernel SVM | low | yes | slow |" in a11.markdown
    tree = next(f for f in book.figures if f.label == "Figure 7.1.1")
    assert tree.page == 33 and tree.section == "7.1 Decision Trees"
    assert "Debt ratio above 0.45?" in tree.inner_text
    ridge = next(t for t in book.tables if t.label == "Table 3.5.1")
    assert "| Sets weights exactly to zero | no | no | yes |" in ridge.markdown
    example = next(p for p in book.paragraphs if p.text.startswith("Worked Example: Reading a fitted model"))
    assert example.page == 16 and "intercept of 40" in example.text


def test_exercises_are_not_indexed(book):
    assert not any("one-hot encoding of the colour sequence" in p.text for p in book.paragraphs)


def test_every_chunk_is_cited_at_the_page_its_text_is_on(book):
    from app.chunking import build_chunks
    ps = book.paragraphs
    halves = [p for prev, p in zip(ps, ps[1:]) if p.page != prev.page and p.text[:1].islower()]
    assert halves == []  # no paragraph left cut in two by a page break
    drift = [c for c in build_chunks(book) if "Data drift is a change" in c.text]
    assert [c.page for c in drift] == [8]


def test_rows_as_sentences():
    md = "| Algorithm | Scales to big data |\n|---|---|\n| Kernel SVM | slow |"
    assert table_rows_as_sentences(md) == "Kernel SVM: Scales to big data slow."

# ------------------------------------------------------------------ answer pipeline

def chunk(i, type_="text", label="", section="3.2 Fitting by Least Squares", page=16, text="..."):
    return Chunk(id=f"c{i}", type=type_, section=section, page=page, label=label, title="", text=text)


class FakeLLM:
    """Streams a canned reply in small pieces, like a real model."""

    def __init__(self, replies):
        self.replies = replies  # model -> reply text, or an exception
        self.calls = []

    def stream_chat(self, messages, models):
        model = models[0]
        self.calls.append(model)
        reply = self.replies[model]
        if isinstance(reply, Exception):
            raise reply
        for i in range(0, len(reply), 3):
            yield model, reply[i:i + 3]


def make(replies, hits=None, sim=0.8, models=("m1", "m2")):
    hits = hits if hits is not None else [Hit(chunk(1), sim, 0.03)]
    llm = FakeLLM(replies)
    return Pipeline(lambda q: hits, llm, list(models), min_similarity=0.3), llm


def test_calculation_result_comes_from_python():
    header = ('{"answerable": true, "used": [1], "premise_false": false, "calculation": '
              '{"expression": "40 + 2.1*area - 1.5*age", "variables": {"area": 70, "age": 5}, '
              '"unit_note": "thousands of dollars", "scale": 1000, "prefix": "$"}}')
    p, _ = make({"m1": header + "\n---\nThe predicted price is {{RESULT}} (Worked Example, page 16)."})
    r = p.ask("House-price model: 70 m², 5 years old. Price?")
    assert "The predicted price is $179,500" in r.answer
    assert "40 + 2.1 × 70 - 1.5 × 5 = 179.5 (thousands of dollars) → $179,500" in r.answer
    assert r.sources == [{"section": "3.2 Fitting by Least Squares", "page": 16, "type": "text", "label": ""}]


def test_several_calculations_fill_numbered_placeholders():
    header = ('{"answerable": true, "used": [1], "calculation": ['
              '{"expression": "TP/flagged", "variables": {"TP": 90, "flagged": 200}}, '
              '{"expression": "TP/frauds", "variables": {"TP": 90, "frauds": 150}}]}')
    p, _ = make({"m1": header + "\n---\nPrecision is {{RESULT1}} and recall is {{RESULT2}}."})
    r = p.ask("Precision and recall?")
    assert r.answer.startswith("Precision is 0.45 and recall is 0.6.")
    assert "90/200 = 0.45" in r.answer and "90/150 = 0.6" in r.answer


def test_percentage_sign_goes_after_the_number():
    header = ('{"answerable": true, "used": [1], "calculation": '
              '{"expression": "TP/flagged", "variables": {"TP": 90, "flagged": 200}, "scale": 100, "prefix": "%"}}')
    p, _ = make({"m1": header + "\n---\nPrecision is {{RESULT}}."})
    assert p.ask("Precision?").answer.startswith("Precision is 45%.")
    p, _ = make({"m1": header.replace('"prefix": "%"', '"suffix": "%"') + "\n---\nPrecision is {{RESULT}}%."})
    assert p.ask("Precision?").answer.startswith("Precision is 45%.")


def test_unanswerable_hides_model_text():
    p, _ = make({"m1": '{"answerable": false, "used": []}\n---\nGPT-4 was released in 2023.'})
    r = p.ask("When was GPT-4 released?")
    assert r.answer == NOT_IN_BOOK and r.sources == []


def test_weak_retrieval_skips_the_llm():
    p, llm = make({"m1": "unused"}, sim=0.1)
    r = p.ask("What is the capital of France?")
    assert r.answer == NOT_IN_BOOK and r.sources == [] and llm.calls == []


def test_bad_header_falls_back_to_next_model():
    p, llm = make({"m1": "Sure! Ridge never sets weights to zero.", "m2": '{"answerable": true, "used": [1]}\n---\nNo.'})
    r = p.ask("Does ridge set weights to zero?")
    assert llm.calls == ["m1", "m2"] and r.answer == "No." and r.model == "m2"


def test_rate_limit_falls_back_then_gives_up():
    p, llm = make({"m1": LLMError("HTTP 429"), "m2": LLMError("timeout")})
    with pytest.raises(LLMError):
        p.ask("anything")
    assert llm.calls == ["m1", "m2"]


def test_sources_only_from_used_excerpts():
    hits = [Hit(chunk(1), 0.8, 0.03), Hit(chunk(2, "table", "Table 3.5.1", "3.5 Regularisation", 18), 0.7, 0.02)]
    p, _ = make({"m1": '{"answerable": true, "used": [2], "premise_false": true}\n---\nNo, only lasso does.'}, hits=hits)
    r = p.ask("Does ridge regression set weights to exactly zero?")
    assert r.sources == [{"section": "3.5 Regularisation", "page": 18, "type": "table", "label": "Table 3.5.1"}]


def test_header_in_code_fence():
    h = parse_header('```json\n{"answerable": true, "used": ["1", 2]}\n```')
    assert h.answerable and h.used == [1, 2]


def test_placeholder_split_across_deltas():
    assert split_safe("price is {{RES") == ("price is ", "{{RES")
    assert split_safe("a { b") == ("a { b", "")
    assert split_safe("recall is {{RESULT2}") == ("recall is ", "{{RESULT2}")
    assert split_safe("recall is {{RESULT2}}") == ("recall is ", "{{RESULT2}}")  # wait for a "%"

# ------------------------------------------------------------------ HTTP layer

@pytest.fixture
def client():
    from app.api import app
    p, _ = make({"m1": '{"answerable": true, "used": [1]}\n---\nAnswer.', "m2": LLMError("x")})
    app.state.pipeline = p
    with TestClient(app) as c:
        yield c
    app.state.pipeline = None


def test_ask_contract(client):
    r = client.post("/ask", json={"question": "What is a residual?"})
    assert r.status_code == 200
    assert r.json() == {"answer": "Answer.", "sources": [
        {"section": "3.2 Fitting by Least Squares", "page": 16, "type": "text", "label": ""}]}


@pytest.mark.parametrize("body", [{"question": ""}, {"question": "   "}, {"question": "x" * 1001}, {}, {"q": "hi"}])
def test_bad_input_is_422(client, body):
    assert client.post("/ask", json=body).status_code == 422


def test_llm_outage_is_503(client):
    from app.api import app
    app.state.pipeline, _ = make({"m1": LLMError("429"), "m2": LLMError("429")})
    r = client.post("/ask", json={"question": "What is a residual?"})
    assert r.status_code == 503 and r.json() == {"detail": "LLM unavailable, try again"}


def test_stream_events(client):
    with client.stream("POST", "/ask/stream", json={"question": "What is a residual?"}) as r:
        body = "".join(r.iter_text())
    assert body.index("event: sources") < body.index("event: token") < body.index("event: done")


# ------------------------------------------------------------------ eval scorer

def test_eval_scoring():
    from scripts.eval import score
    q = {"must_include": [["reject"], ["0.45"]], "source": {"label": "Figure 7.1.1"}}
    src = [{"section": "7.1 Decision Trees", "page": 33, "type": "figure", "label": "Figure 7.1.1"}]
    assert score(q, "Reject: 0.5 is above 0.45.", src) == (True, [])
    assert not score(q, "Approve.", src)[0]
    assert score({"refuse": True}, NOT_IN_BOOK, []) == (True, [])
    assert not score({"refuse": True}, "Paris.", [])[0]


def test_keyword_only_search_skips_similarity_gate():
    """A question the embedding filter rejects is searched by keywords only."""
    hits = [Hit(chunk(1), None, 0.4)]
    p, llm = make({"m1": '{"answerable": true, "used": [1]}\n---\nYes.'}, hits=hits)
    assert p.ask("Define supervised learning").answer == "Yes." and llm.calls == ["m1"]


def test_daily_limit_is_not_retried(monkeypatch):
    import httpx
    from app.config import Settings
    from app.openrouter import DailyLimit, OpenRouter
    calls = []

    def handler(request):
        calls.append(1)
        return httpx.Response(429, text='{"error":{"message":"Rate limit exceeded: free-models-per-day-high-balance."}}')

    c = OpenRouter(Settings(openrouter_api_key="k"))
    c.http = httpx.Client(base_url="https://x", transport=httpx.MockTransport(handler))
    with pytest.raises(DailyLimit):
        c.embed(["a"])
    assert calls == [1]
