"""
Builds a simple dependency graph: which files import/reference which other files
in the SAME project. This is heuristic-based path/name matching, not a full
module resolver — good enough to show the shape of a project, not perfect for
huge monorepos.
"""
import ast
import os
import re


def _py_deps(content: str):
    deps = set()
    try:
        tree = ast.parse(content)
    except SyntaxError:
        return deps
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                deps.add(alias.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                deps.add(node.module.split(".")[0])
    return deps


_JS_IMPORT_RE = re.compile(r"""(?:import\s+.*?from\s+|require\()\s*['"]([^'"]+)['"]""")


def _js_deps(content: str):
    return set(m.group(1) for m in _JS_IMPORT_RE.finditer(content))


_HTML_REF_RE = re.compile(r"""(?:src|href)\s*=\s*['"]([^'"]+)['"]""")


def _html_deps(content: str):
    return set(m.group(1) for m in _HTML_REF_RE.finditer(content) if not m.group(1).startswith(("http://", "https://", "//")))


def _stem(path: str) -> str:
    return os.path.splitext(os.path.basename(path))[0]


def build_dependency_graph(files):
    """
    files: list of dicts {path, language, content}
    returns {"nodes": [path, ...], "edges": [{"from": path, "to": path}, ...]}
    """
    all_paths = [f["path"] for f in files]
    stem_index = {}
    for p in all_paths:
        stem_index.setdefault(_stem(p), []).append(p)

    edges = []
    for f in files:
        content = f.get("content") or ""
        if not content:
            continue
        current = f["path"]
        lang = f["language"]

        raw_refs = set()
        if lang == "python":
            raw_refs = _py_deps(content)
        elif lang in ("javascript", "typescript"):
            raw_refs = _js_deps(content)
        elif lang == "html":
            raw_refs = _html_deps(content)
        else:
            continue

        for ref in raw_refs:
            ref_stem = _stem(ref)
            targets = stem_index.get(ref_stem, [])
            for t in targets:
                if t != current:
                    edges.append({"from": current, "to": t})

    seen = set()
    unique_edges = []
    for e in edges:
        key = (e["from"], e["to"])
        if key not in seen:
            seen.add(key)
            unique_edges.append(e)

    involved_nodes = set()
    for e in unique_edges:
        involved_nodes.add(e["from"])
        involved_nodes.add(e["to"])

    return {"nodes": sorted(involved_nodes), "edges": unique_edges}
