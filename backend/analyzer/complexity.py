"""
Assigns a rough complexity badge to a file: simple / moderate / complex.
For Python, this is based on real branching/structure complexity (like a lightweight
cyclomatic complexity count). For everything else, it's based on how much there
is to explain (number of explained lines/rules).
"""
import ast


def _python_complexity_score(source: str) -> int:
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return -1  # signals "unknown"
    score = 0
    for node in ast.walk(tree):
        if isinstance(node, (ast.If, ast.For, ast.AsyncFor, ast.While, ast.Try,
                              ast.ExceptHandler, ast.With, ast.AsyncWith, ast.BoolOp)):
            score += 1
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            score += 1
    return score


def compute_complexity(language: str, source: str, explanation_count: int):
    """Returns (label, reason) where label is 'simple' | 'moderate' | 'complex' | 'unknown'."""
    if not source.strip():
        return "simple", "This file is empty or has almost nothing in it."

    if language == "python":
        score = _python_complexity_score(source)
        if score == -1:
            return "unknown", "Couldn't parse this file to measure complexity (syntax error)."
        if score <= 3:
            return "simple", f"Only {score} branching/definition point(s) (if/for/while/try/function/class) — straightforward to read top to bottom."
        elif score <= 12:
            return "moderate", f"{score} branching/definition points — has some real logic, worth a careful read."
        else:
            return "complex", f"{score} branching/definition points — this file does a lot; budget extra time to understand it before an interview."

    # generic heuristic for JS/HTML/CSS/etc: based on how many things there were to explain
    n = explanation_count
    if n <= 8:
        return "simple", f"Only {n} notable line(s)/rule(s) — quick to review."
    elif n <= 25:
        return "moderate", f"{n} notable line(s)/rule(s) — has meaningful structure."
    else:
        return "complex", f"{n} notable line(s)/rule(s) — a substantial file, worth extra review time."
