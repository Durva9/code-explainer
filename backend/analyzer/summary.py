"""
Generates a short, human-readable paragraph describing the project as a whole,
based on detected tech stack and file structure -- no external AI call needed.
"""

ENTRY_POINT_NAMES = {"main.py", "app.py", "manage.py", "index.html", "index.js", "server.py"}


def generate_summary(name: str, tech_stack, files):
    total = len(files)
    entry_points = [f["path"] for f in files if f["path"].split("/")[-1].lower() in ENTRY_POINT_NAMES]

    has_backend = any(t in tech_stack for t in ("Python", "FastAPI", "Flask", "Django", "Node/JavaScript"))
    has_frontend = any(t in tech_stack for t in ("HTML/CSS frontend", "React", "TypeScript"))
    has_db = any(t in tech_stack for t in ("PostgreSQL/SQL",))
    has_docker = "Docker" in tech_stack

    stack_txt = ", ".join(tech_stack) if tech_stack else "a mix of file types"

    shape_bits = []
    if has_backend and has_frontend:
        shape_bits.append("a full-stack project with both backend logic and a frontend UI")
    elif has_backend:
        shape_bits.append("primarily a backend/server-side project")
    elif has_frontend:
        shape_bits.append("primarily a frontend/UI project")
    if has_db:
        shape_bits.append("talks to a SQL database")
    if has_docker:
        shape_bits.append("is set up to run in Docker")

    shape_txt = "; it's " + ", and ".join(shape_bits) + "." if shape_bits else "."
    entry_txt = f" It looks like execution starts from {', '.join(entry_points)}." if entry_points else ""

    return (
        f"'{name}' is built with {stack_txt}, spread across {total} file(s){shape_txt}"
        f"{entry_txt} Use the file tree on the left to see, file by file, why each one exists "
        f"and what its code actually does — that's the fastest way to be able to defend this "
        f"project's design out loud."
    )
