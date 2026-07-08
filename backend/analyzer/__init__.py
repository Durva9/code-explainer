import os
from .python_analyzer import explain_python
from .js_analyzer import explain_js
from .html_analyzer import explain_html
from .css_analyzer import explain_css
from .generic_analyzer import explain_json, explain_dockerfile, explain_env, explain_generic_text
from .file_purpose import guess_file_purpose, detect_tech_stack

LANGUAGE_BY_EXT = {
    ".py": "python", ".js": "javascript", ".jsx": "javascript", ".ts": "typescript", ".tsx": "typescript",
    ".html": "html", ".htm": "html", ".css": "css", ".json": "json", ".md": "markdown",
    ".sql": "sql", ".sh": "bash", ".yml": "yaml", ".yaml": "yaml", ".txt": "text",
}


def detect_language(filename: str) -> str:
    name = filename.lower()
    if name == "dockerfile":
        return "dockerfile"
    if name == ".env" or name.startswith(".env."):
        return "env"
    ext = os.path.splitext(name)[1]
    return LANGUAGE_BY_EXT.get(ext, "text")


def explain_file(filename: str, source: str):
    lang = detect_language(filename)
    try:
        if lang == "python":
            return lang, explain_python(source)
        if lang in ("javascript", "typescript"):
            return lang, explain_js(source)
        if lang == "html":
            return lang, explain_html(source)
        if lang == "css":
            return lang, explain_css(source)
        if lang == "json":
            return lang, explain_json(source)
        if lang == "dockerfile":
            return lang, explain_dockerfile(source)
        if lang == "env":
            return lang, explain_env(source)
        return lang, explain_generic_text(source)
    except Exception as e:
        return lang, [{"line": 0, "code": "", "explanation": f"Couldn't fully analyze this file automatically ({e}). You can still read the raw code above."}]
