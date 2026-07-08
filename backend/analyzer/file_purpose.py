"""
Heuristics for figuring out *why a file exists* in a project.
This is what answers: "why is this particular file here, and what does it contribute?"
"""
import os

EXACT_NAME_PURPOSES = {
    "main.py": "The entry point of the Python application. This is usually the file you run to start everything.",
    "app.py": "The entry point / core app-setup file. Often creates the main application object (Flask/FastAPI/etc.).",
    "manage.py": "Django's command-line utility for running the server, migrations, and admin tasks.",
    "requirements.txt": "Lists every Python package this project depends on, so anyone can recreate the environment with 'pip install -r requirements.txt'.",
    "package.json": "Describes the JavaScript/Node project: its name, dependencies, scripts (like 'npm start'), and metadata.",
    "package-lock.json": "Auto-generated file that locks the exact version of every JS dependency, so installs are reproducible.",
    "yarn.lock": "Auto-generated lock file (Yarn's version of package-lock.json) pinning exact dependency versions.",
    "tsconfig.json": "Configuration for the TypeScript compiler (how strict it is, which JS version to output, etc.).",
    "dockerfile": "Instructions for building a Docker image of this project — i.e. how to package it so it runs identically anywhere.",
    "docker-compose.yml": "Defines and wires together multiple Docker containers (e.g. your app + a database) so they can run together with one command.",
    ".env": "Stores environment variables (secrets, API keys, config) that should NOT be hard-coded or committed to git.",
    ".gitignore": "Tells git which files/folders to never track (e.g. secrets, build artifacts, node_modules).",
    "readme.md": "Human-facing documentation explaining what the project is and how to run it.",
    "license": "The legal license under which this code is shared/used.",
    "index.html": "The main HTML page — usually the first thing the browser loads for a web app.",
    "index.js": "Often the entry point of a JS module or frontend app.",
    "index.css": "The main stylesheet.",
    "style.css": "Stylesheet controlling the visual appearance (colors, layout, spacing, fonts) of the HTML pages.",
    "app.js": "Usually the main JavaScript logic file that drives interactivity on the page.",
    "webpack.config.js": "Configuration for Webpack, a tool that bundles your JS/CSS/assets into files a browser can load efficiently.",
    "vite.config.js": "Configuration for Vite, a fast frontend build tool/dev server.",
    "babel.config.js": "Configuration for Babel, which converts modern/experimental JS into a version older browsers can run.",
    "alembic.ini": "Configuration for Alembic, a database migration tool used with SQLAlchemy.",
    "pytest.ini": "Configuration for the pytest testing framework (test discovery rules, markers, etc.).",
    "setup.py": "Packaging script that defines how this Python project is built/installed as a distributable package.",
    "pyproject.toml": "Modern, unified configuration file for Python packaging and tooling (build system, dependencies, linters).",
}

DIR_HINTS = [
    ("templates", "Holds HTML template files (often Jinja2/Django templates) that the backend fills in with data before sending to the browser."),
    ("static", "Holds static assets served as-is: CSS, JavaScript, images, fonts — files that don't change per-request."),
    ("migrations", "Holds auto-generated database migration files — step-by-step instructions for evolving the database schema over time."),
    ("tests", "Holds automated test files that check your code behaves correctly."),
    ("test", "Holds automated test files that check your code behaves correctly."),
    ("routes", "Holds route/endpoint definitions — the code that decides what happens when a particular URL is visited."),
    ("routers", "Holds route/endpoint definitions (FastAPI calls these 'routers') — code that maps URLs to logic."),
    ("models", "Holds data model definitions — usually classes describing database tables or core data structures."),
    ("schemas", "Holds schema definitions (often Pydantic) describing the exact shape/validation rules of data going in and out of the API."),
    ("controllers", "Holds controller logic — the code that receives a request, coordinates work, and returns a response."),
    ("views", "Holds view logic — code that decides what the user sees for a given request."),
    ("components", "Holds reusable UI building blocks (common in React/Vue-style frontends)."),
    ("public", "Holds files served publicly as-is, without any build processing."),
    ("assets", "Holds media/design assets like images, icons, or fonts used by the project."),
    ("node_modules", "Auto-generated folder holding every installed JS dependency. Never edited by hand, never worth reading line-by-line."),
    ("venv", "A Python virtual environment — an isolated folder holding this project's exact package versions."),
    (".git", "Git's internal bookkeeping folder that tracks version history. Not part of your actual code."),
    ("config", "Holds configuration files that control app behavior without changing code."),
    ("utils", "Holds small reusable helper functions used across the project."),
    ("helpers", "Holds small reusable helper functions used across the project."),
    ("services", "Holds business-logic/service code that talks to external systems (DB, APIs, etc.), kept separate from route handlers."),
]

EXT_PURPOSES = {
    ".py": "A Python source file — contains executable logic for the backend/application.",
    ".js": "A JavaScript source file — contains logic that runs (usually in the browser) to make the page interactive.",
    ".jsx": "A React component file — mixes JavaScript with HTML-like syntax (JSX) to describe UI.",
    ".ts": "A TypeScript source file — JavaScript with static types added for safety.",
    ".tsx": "A React component file written in TypeScript.",
    ".html": "An HTML file — defines the structure/content of a web page.",
    ".css": "A CSS file — defines the visual styling of HTML elements.",
    ".json": "A JSON data/config file — structured data meant to be read by code, not prose.",
    ".yml": "A YAML config file — human-readable structured configuration.",
    ".yaml": "A YAML config file — human-readable structured configuration.",
    ".sql": "A SQL file — contains raw database queries or schema definitions.",
    ".md": "A Markdown documentation file — human-facing notes, not executed by the program.",
    ".sh": "A shell script — a sequence of terminal commands automated into one runnable file.",
    ".txt": "A plain text file, likely holding notes, data, or a dependency list.",
}


def guess_file_purpose(rel_path: str) -> str:
    parts = rel_path.replace("\\", "/").split("/")
    filename = parts[-1]
    lower_name = filename.lower()

    if lower_name in EXACT_NAME_PURPOSES:
        return EXACT_NAME_PURPOSES[lower_name]

    for folder in parts[:-1]:
        if folder.lower() in dict(DIR_HINTS):
            return dict(DIR_HINTS)[folder.lower()]

    ext = os.path.splitext(filename)[1].lower()
    if ext in EXT_PURPOSES:
        return EXT_PURPOSES[ext]

    return "A supporting file in the project. Its exact role depends on its contents — open it to see the per-line explanation."


def detect_tech_stack(all_paths):
    stack = set()
    lower_paths = [p.lower() for p in all_paths]
    checks = {
        "Python": lambda: any(p.endswith(".py") for p in lower_paths),
        "FastAPI": lambda: any("fastapi" in p for p in lower_paths) ,
        "Flask": lambda: any("flask" in p for p in lower_paths),
        "Django": lambda: any(p.endswith("manage.py") for p in lower_paths),
        "React": lambda: any(p.endswith(".jsx") or p.endswith(".tsx") for p in lower_paths),
        "Node/JavaScript": lambda: any(p.endswith("package.json") for p in lower_paths),
        "TypeScript": lambda: any(p.endswith(".ts") or p.endswith(".tsx") for p in lower_paths),
        "PostgreSQL/SQL": lambda: any(p.endswith(".sql") for p in lower_paths),
        "Docker": lambda: any("dockerfile" in p for p in lower_paths),
        "HTML/CSS frontend": lambda: any(p.endswith(".html") for p in lower_paths),
    }
    for name, check in checks.items():
        try:
            if check():
                stack.add(name)
        except Exception:
            pass
    return sorted(stack)
