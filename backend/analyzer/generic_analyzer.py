"""
Fallback explanation for file types that aren't code in the traditional sense
(JSON, YAML, .env, Dockerfile, plain text, markdown, etc.)
"""
import json


def explain_json(source: str):
    results = []
    try:
        data = json.loads(source)
        if isinstance(data, dict):
            for key in data.keys():
                results.append({"line": 0, "code": f'"{key}": ...', "explanation": f"A top-level JSON field named '{key}', holding configuration or data used by the program."})
        elif isinstance(data, list):
            results.append({"line": 0, "code": "[ ... ]", "explanation": f"A JSON list/array with {len(data)} item(s)."})
        if not results:
            results.append({"line": 0, "code": "", "explanation": "An empty or simple JSON value."})
    except Exception:
        results.append({"line": 0, "code": "", "explanation": "This JSON file couldn't be parsed — it may be malformed, or is actually JSONC/JSON5 with comments."})
    return results


def explain_dockerfile(source: str):
    results = []
    instr_meanings = {
        "FROM": "Sets the base image this container starts from (an existing OS + software snapshot).",
        "RUN": "Runs a command while BUILDING the image (e.g. installing packages).",
        "COPY": "Copies files from your project into the image.",
        "ADD": "Like COPY, but can also fetch URLs and auto-extract archives.",
        "WORKDIR": "Sets the working directory inside the container for subsequent instructions.",
        "CMD": "Sets the default command that runs when a container starts from this image.",
        "ENTRYPOINT": "Sets the fixed main command for the container (harder to override than CMD).",
        "EXPOSE": "Documents which network port the container listens on.",
        "ENV": "Sets an environment variable available inside the container.",
        "ARG": "Defines a build-time variable that can be passed in when building the image.",
    }
    for i, line in enumerate(source.splitlines(), start=1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        instr = stripped.split()[0].upper()
        meaning = instr_meanings.get(instr, "A Docker build instruction.")
        results.append({"line": i, "code": stripped, "explanation": meaning})
    return results or [{"line": 1, "code": "", "explanation": "An empty Dockerfile."}]


def explain_env(source: str):
    results = []
    for i, line in enumerate(source.splitlines(), start=1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        key = stripped.split("=")[0]
        results.append({"line": i, "code": f"{key}=***", "explanation": f"Sets an environment variable '{key}' — a piece of configuration/secret read by the app at runtime, kept out of the source code itself."})
    return results or [{"line": 1, "code": "", "explanation": "An empty .env file."}]


def explain_generic_text(source: str):
    lines = source.splitlines()
    return [{"line": 0, "code": "", "explanation": f"A plain text/documentation file with {len(lines)} line(s). It's read by humans, not executed by the program."}]
