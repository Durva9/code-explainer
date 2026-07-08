# Code Explainer

Upload the zip of ANY project you built (even if AI wrote all of it), and this tool explains:
- **Why every file exists** — what it contributes to the project (based on its name, location, and extension).
- **What every line/statement does**, in plain English — real static analysis (Python's `ast` module, an HTML/CSS parser, and JS pattern-matching), not guesswork.

This is built so that after using it on a project, you can actually explain that project in an interview.

## Tech stack
- Backend: **Python + FastAPI + PostgreSQL** (via SQLAlchemy)
- Frontend: plain **HTML + CSS + JavaScript** (no framework, no build step)

## 1. Set up PostgreSQL

Create a database (adjust name/user/password as you like):

```bash
psql -U postgres -c "CREATE DATABASE code_explainer;"
```

Then set the connection string as an environment variable before running the backend:

```bash
export DATABASE_URL="postgresql://postgres:YOUR_PASSWORD@localhost:5432/code_explainer"
```

(On Windows PowerShell: `$env:DATABASE_URL="postgresql://postgres:YOUR_PASSWORD@localhost:5432/code_explainer"`)

If you don't set `DATABASE_URL`, it defaults to `postgresql://postgres:postgres@localhost:5432/code_explainer`.

## 2. Run the backend

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

The API now runs at `http://localhost:8000`. Tables are created automatically on first run.

## 3. Run the frontend

The frontend is plain static files — no build step needed. Easiest way:

```bash
cd frontend
python -m http.server 5500
```

Then open `http://localhost:5500` in your browser.

(If you open `index.html` by double-clicking instead, the browser's CORS rules can sometimes block API calls — using a local server avoids that.)

## 4. Use it

1. Zip up any project folder (e.g. `zip -r myproject.zip myproject/`, or just right-click → "Compress" on your OS).
2. Drag that zip onto the upload box.
3. Browse the file tree on the left. Click any file to see:
   - Why that file exists in the project
   - Every line/statement, explained in plain English, next to the actual code

`node_modules`, `venv`, `.git`, `__pycache__`, and build output folders are automatically skipped so you're not drowning in noise.

## How the "understanding" is generated (no external AI API calls)

- **Python** files: parsed with Python's built-in `ast` module. Every statement (imports, function/class defs, loops, conditionals, try/except, assignments, etc.) is matched to a plain-English template describing exactly what that construct does.
- **JavaScript/TypeScript**: line-by-line pattern matching against ~30 common constructs (functions, arrow functions, imports/exports, promises, `fetch`, DOM manipulation, etc.).
- **HTML**: parsed with Python's `html.parser`; each tag and its notable attributes are matched against a dictionary of ~35 common tags/attributes.
- **CSS**: rules are split into selector + declarations; each selector type (class/id/tag/pseudo-class/media query) and ~30 common properties are explained.
- **Everything else** (JSON, `.env`, Dockerfile, plain text): explained with lighter, format-specific heuristics.

This means the explanations are 100% free and run instantly — no API keys, no rate limits, no per-request cost. The tradeoff is that the explanations describe **what each construct does structurally**, not deep business-specific reasoning about *why* you chose that particular approach — you'll still want to think through your own design decisions, but you'll know exactly what every line and file is doing.

## Extending it further (optional ideas)
- Swap the JS heuristics for a real parser (e.g. `esprima` via pip) for AST-level JS explanations like the Python analyzer has.
- Add user accounts so multiple people can keep their own project history in the same database.

## Features

- **Persistent project history** — every project you upload is saved in Postgres. Click "↺ New project" to see and reopen past projects without re-uploading.
- **Cheat sheet export** — the "📄 Cheat sheet" button downloads a Markdown file with the project summary and every file's purpose + line-by-line explanations, for offline interview review. Open it in any Markdown viewer, or print it to PDF from your browser/editor.
- **Quiz me mode** — the "🧠 Quiz me" button rehearses you with questions like "why does this file exist" and "what does this line do", pulled straight from the real analysis.
- **Complexity badges** — each file gets a simple/moderate/complex badge (dot in the tree, badge in the file header) based on real branching complexity for Python, or heuristics for other languages.
- **Dependency graph** — the "🕸️ Graph" button shows which files import/reference which others (Python imports, JS imports/require, HTML `<script src>`/`<link href>`), so you can explain how the pieces connect.
- **Auto-generated project summary** — a one-paragraph description of the whole project (stack, shape, entry point) shown on the overview screen.
- **Click-to-highlight** — click any line of code to flash the matching explanation card (and vice versa), so it's obvious which explanation goes with which line.

