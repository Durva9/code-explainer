"""
Explains Python source code line-by-line / statement-by-statement using the
built-in `ast` module — this is real static analysis, not guessing from text.
"""
import ast


def _unparse(node):
    try:
        return ast.unparse(node)
    except Exception:
        return ""


def _explain_node(node) -> str:
    t = type(node).__name__

    if isinstance(node, ast.Import):
        names = ", ".join(a.name for a in node.names)
        return f"Imports the '{names}' module/package so its code can be used below."

    if isinstance(node, ast.ImportFrom):
        names = ", ".join(a.name for a in node.names)
        mod = node.module or ""
        return f"Imports specific names ({names}) from the '{mod}' module, instead of importing the whole module."

    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
        args = [a.arg for a in node.args.args]
        prefix = "an async " if isinstance(node, ast.AsyncFunctionDef) else "a "
        decorators = ""
        if node.decorator_list:
            decorators = " It's decorated with " + ", ".join("@" + _unparse(d) for d in node.decorator_list) + ", which modifies or registers this function (e.g. as an API route)."
        return f"Defines {prefix}function called '{node.name}' that takes ({', '.join(args) or 'no arguments'}). Nothing inside it runs until it's called.{decorators}"

    if isinstance(node, ast.ClassDef):
        bases = ", ".join(_unparse(b) for b in node.bases) if node.bases else ""
        base_txt = f" (inherits from {bases})" if bases else ""
        return f"Defines a class called '{node.name}'{base_txt} — a blueprint for creating objects that bundle data and behavior together."

    if isinstance(node, ast.Return):
        val = _unparse(node.value) if node.value is not None else ""
        return f"Exits the current function and sends back the value '{val}' as its result." if val else "Exits the current function without sending back a value."

    if isinstance(node, ast.Assign):
        targets = ", ".join(_unparse(t) for t in node.targets)
        val = _unparse(node.value)
        return f"Creates/updates the variable(s) '{targets}' and stores the value of '{val}' in them."

    if isinstance(node, ast.AnnAssign):
        target = _unparse(node.target)
        ann = _unparse(node.annotation)
        return f"Declares '{target}' as a variable of type '{ann}', giving a hint about what kind of data it should hold."

    if isinstance(node, ast.AugAssign):
        target = _unparse(node.target)
        op = type(node.op).__name__
        return f"Updates '{target}' in-place using a '{op}' operation (e.g. += adds to the existing value instead of replacing it)."

    if isinstance(node, ast.If):
        cond = _unparse(node.test)
        return f"Checks the condition '{cond}'. If it's true, the indented block right below runs; otherwise it's skipped (or the 'else' branch runs)."

    if isinstance(node, (ast.For, ast.AsyncFor)):
        target = _unparse(node.target)
        it = _unparse(node.iter)
        return f"Loops over '{it}', running the indented block once for each item, with the current item stored in '{target}' each time."

    if isinstance(node, (ast.While,)):
        cond = _unparse(node.test)
        return f"Repeats the indented block over and over as long as '{cond}' stays true."

    if isinstance(node, ast.Try):
        return "Attempts to run the indented block, but if an error happens partway through, control jumps to the matching 'except' block instead of crashing the program."

    if isinstance(node, ast.ExceptHandler):
        typ = _unparse(node.type) if node.type else "any error"
        name = f" as '{node.name}'" if node.name else ""
        return f"Catches {typ}{name} if it happens in the 'try' block above, and runs this block to handle it gracefully."

    if isinstance(node, (ast.With, ast.AsyncWith)):
        items = ", ".join(_unparse(i.context_expr) for i in node.items)
        return f"Opens a managed resource/context ('{items}') that automatically gets cleaned up (e.g. a file closed, a connection released) once the indented block finishes, even if an error occurs."

    if isinstance(node, ast.Raise):
        exc = _unparse(node.exc) if node.exc else ""
        return f"Deliberately triggers an error ('{exc}') to signal that something went wrong and normal execution should stop here."

    if isinstance(node, ast.Global):
        return f"Tells Python that '{', '.join(node.names)}' refers to the variable defined outside this function, not a new local one."

    if isinstance(node, ast.Nonlocal):
        return f"Tells Python that '{', '.join(node.names)}' refers to a variable in an enclosing function, not a new local one."

    if isinstance(node, ast.Break):
        return "Immediately exits the current loop, skipping any remaining iterations."

    if isinstance(node, ast.Continue):
        return "Skips the rest of this loop iteration and jumps straight to the next one."

    if isinstance(node, ast.Pass):
        return "A deliberate no-op placeholder — does nothing, used when Python's syntax requires a body but there's nothing to do yet."

    if isinstance(node, ast.Expr):
        val = node.value
        if isinstance(val, ast.Call):
            func_name = _unparse(val.func)
            return f"Calls '{func_name}(...)' for its side effect (e.g. printing something, saving to a database, sending a request) — its return value isn't stored anywhere."
        return f"Evaluates the expression '{_unparse(val)}' (its result is not stored anywhere)."

    return f"Runs a '{t}' statement: {_unparse(node)}"


def explain_python(source: str):
    """
    Returns a list of dicts: {line, code, explanation}
    covering every top-level and nested statement in the file, in source order.
    """
    try:
        tree = ast.parse(source)
    except SyntaxError as e:
        return [{"line": e.lineno or 0, "code": (source.splitlines()[e.lineno - 1] if e.lineno and e.lineno <= len(source.splitlines()) else ""),
                 "explanation": f"⚠️ This file has a Python syntax error at line {e.lineno}: {e.msg}. Fix that first — everything after it can't be reliably explained."}]

    lines = source.splitlines()
    results = []
    seen_lines = set()

    def walk(node):
        for child in ast.iter_child_nodes(node):
            if isinstance(child, ast.stmt):
                lineno = getattr(child, "lineno", None)
                if lineno and lineno not in seen_lines:
                    seen_lines.add(lineno)
                    code_line = lines[lineno - 1].strip() if lineno <= len(lines) else ""
                    results.append({
                        "line": lineno,
                        "code": code_line,
                        "explanation": _explain_node(child),
                    })
                walk(child)
            elif isinstance(child, ast.ExceptHandler):
                lineno = getattr(child, "lineno", None)
                if lineno and lineno not in seen_lines:
                    seen_lines.add(lineno)
                    code_line = lines[lineno - 1].strip() if lineno <= len(lines) else ""
                    results.append({"line": lineno, "code": code_line, "explanation": _explain_node(child)})
                walk(child)
            else:
                walk(child)

    walk(tree)
    results.sort(key=lambda r: r["line"])
    return results
