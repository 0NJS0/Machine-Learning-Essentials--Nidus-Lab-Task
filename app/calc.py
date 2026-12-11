"""Evaluate the arithmetic the LLM reads out of the book, without eval().

The LLM supplies an expression such as "40 + 2.1*area - 1.5*age" and the values
{"area": 70, "age": 5}. Only numbers, those variable names, + - * / ** %,
brackets and a few maths functions are accepted; anything else is rejected
before it runs.
"""

from __future__ import annotations

import ast
import math
import operator
import re

BIN_OPS = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
    ast.Div: operator.truediv, ast.Pow: operator.pow, ast.Mod: operator.mod,
}
UNARY_OPS = {ast.UAdd: operator.pos, ast.USub: operator.neg}
FUNCS = {
    "exp": math.exp, "log": math.log, "ln": math.log, "log2": math.log2,
    "log10": math.log10, "sqrt": math.sqrt, "abs": abs, "min": min, "max": max,
    "round": round,
}
CONSTS = {"e": math.e, "pi": math.pi}
MAX_LEN = 300
MAX_POWER = 100


class CalcError(ValueError):
    pass


def normalise(expr: str) -> str:
    """Accept the typography the book and LLMs use: × ÷ − ^ and thousands spaces."""
    expr = expr.replace("×", "*").replace("·", "*").replace("÷", "/").replace("−", "-")
    expr = expr.replace("^", "**")
    expr = re.sub(r"(?<=\d)[ ,](?=\d{3}\b)", "", expr)  # 10 000 / 10,000 -> 10000
    return expr


def evaluate(expression: str, variables: dict[str, float] | None = None) -> float:
    expr = normalise(expression or "").strip()
    if not expr:
        raise CalcError("empty expression")
    if len(expr) > MAX_LEN:
        raise CalcError("expression too long")
    names = {**CONSTS}
    for k, v in (variables or {}).items():
        try:
            names[str(k)] = float(v)
        except (TypeError, ValueError):
            raise CalcError(f"variable {k!r} is not a number: {v!r}") from None
    try:
        tree = ast.parse(expr, mode="eval")
    except SyntaxError as exc:
        raise CalcError(f"not an arithmetic expression: {expression!r}") from exc

    def ev(node):
        if isinstance(node, ast.Expression):
            return ev(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
            return float(node.value)
        if isinstance(node, ast.Name):
            if node.id in names:
                return names[node.id]
            raise CalcError(f"unknown name {node.id!r}")
        if isinstance(node, ast.BinOp) and type(node.op) in BIN_OPS:
            left, right = ev(node.left), ev(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > MAX_POWER:
                raise CalcError("exponent too large")
            return BIN_OPS[type(node.op)](left, right)
        if isinstance(node, ast.UnaryOp) and type(node.op) in UNARY_OPS:
            return UNARY_OPS[type(node.op)](ev(node.operand))
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                and node.func.id in FUNCS and not node.keywords):
            return float(FUNCS[node.func.id](*[ev(a) for a in node.args]))
        raise CalcError(f"not allowed in a calculation: {ast.dump(node)[:60]}")

    try:
        result = ev(tree)
    except ZeroDivisionError:
        raise CalcError("division by zero") from None
    except (OverflowError, ValueError) as exc:
        if isinstance(exc, CalcError):
            raise
        raise CalcError(str(exc)) from None
    if isinstance(result, complex) or math.isnan(result) or math.isinf(result):
        raise CalcError("result is not a finite real number")
    return result


def fmt(x: float) -> str:
    """179.5 -> '179.5', 179500.0 -> '179,500', 0.8807970779 -> '0.8808'."""
    if x == int(x) and abs(x) < 1e15:
        return f"{int(x):,}" if abs(x) >= 10000 else str(int(x))
    if abs(x) >= 100:
        return f"{x:,.2f}".rstrip("0").rstrip(".")
    return f"{x:.4g}"


def substitute(expression: str, variables: dict[str, float]) -> str:
    """Show the working: '40 + 2.1*area' with area=70 -> '40 + 2.1 × 70'."""
    out = expression
    for k in sorted(variables, key=len, reverse=True):
        out = re.sub(rf"\b{re.escape(str(k))}\b", fmt(float(variables[k])), out)
    return out.replace("**", "^").replace("*", " × ").replace("  ", " ")
