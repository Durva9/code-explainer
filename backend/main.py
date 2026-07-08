import os
import shutil
import zipfile
import tempfile

from fastapi import FastAPI, UploadFile, File, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from sqlalchemy.orm import Session

from database import Base, engine, get_db
from models import Project, ProjectFile
from analyzer import explain_file, detect_language
from analyzer.file_purpose import guess_file_purpose, detect_tech_stack
from analyzer.complexity import compute_complexity
from analyzer.dependency_graph import build_dependency_graph
from analyzer.quiz import generate_quiz
from analyzer.summary import generate_summary
import schemas

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Code Explainer API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Folders/files we don't want to pollute the tree or explanations with
SKIP_DIR_NAMES = {"node_modules", ".git", "venv", "__pycache__", ".idea", ".vscode", "dist", "build", ".next"}
MAX_FILE_BYTES = 300_000  # skip storing/analyzing huge files (e.g. bundled/minified js, lockfiles)
BINARY_EXTS = {".png", ".jpg", ".jpeg", ".gif", ".ico", ".svg", ".woff", ".woff2", ".ttf", ".eot",
               ".pdf", ".zip", ".exe", ".dll", ".so", ".pyc", ".mp4", ".mp3", ".db", ".sqlite3"}


def _analyze_content(path: str, language: str, content: str):
    """Runs the explanation engine + complexity scoring for one file's content."""
    if not content:
        return [], "simple", "Binary, too large, or empty — nothing to analyze."
    _, explanations = explain_file(os.path.basename(path), content)
    label, reason = compute_complexity(language, content, len(explanations))
    return explanations, label, reason


@app.post("/api/upload", response_model=schemas.UploadResponse)
async def upload_project(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename.lower().endswith(".zip"):
        raise HTTPException(400, "Please upload a .zip file of your project.")

    work_dir = tempfile.mkdtemp(prefix="codeexp_")
    zip_path = os.path.join(work_dir, "upload.zip")
    with open(zip_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    extract_dir = os.path.join(work_dir, "extracted")
    os.makedirs(extract_dir, exist_ok=True)
    try:
        with zipfile.ZipFile(zip_path) as zf:
            zf.extractall(extract_dir)
    except zipfile.BadZipFile:
        shutil.rmtree(work_dir, ignore_errors=True)
        raise HTTPException(400, "That doesn't look like a valid zip file.")

    all_rel_paths = []
    for root, dirs, filenames in os.walk(extract_dir):
        dirs[:] = [d for d in dirs if d not in SKIP_DIR_NAMES and not d.startswith(".git")]
        for fname in filenames:
            full = os.path.join(root, fname)
            rel = os.path.relpath(full, extract_dir)
            all_rel_paths.append(rel)

    tech_stack = detect_tech_stack(all_rel_paths)

    project_name = os.path.splitext(file.filename)[0]
    project = Project(name=project_name, tech_stack=",".join(tech_stack))
    db.add(project)
    db.commit()
    db.refresh(project)

    file_nodes = []
    for rel in sorted(all_rel_paths):
        ext = os.path.splitext(rel)[1].lower()
        full_path = os.path.join(extract_dir, rel)
        size = os.path.getsize(full_path)
        purpose = guess_file_purpose(rel)
        language = detect_language(os.path.basename(rel))
        rel_norm = rel.replace("\\", "/")

        content = ""
        if ext not in BINARY_EXTS and size <= MAX_FILE_BYTES:
            try:
                with open(full_path, "r", encoding="utf-8", errors="replace") as f:
                    content = f.read()
            except Exception:
                content = ""

        pf = ProjectFile(
            project_id=project.id,
            path=rel_norm,
            language=language,
            purpose=purpose,
            size_bytes=size,
            content=content,
        )
        db.add(pf)

        _, complexity, complexity_reason = _analyze_content(rel_norm, language, content)
        file_nodes.append(schemas.FileNode(
            path=rel_norm, is_dir=False, language=language, purpose=purpose,
            complexity=complexity, complexity_reason=complexity_reason,
        ))

    db.commit()
    shutil.rmtree(work_dir, ignore_errors=True)

    return schemas.UploadResponse(project_id=project.id, name=project_name, tech_stack=tech_stack, files=file_nodes)


@app.get("/api/projects", response_model=list[schemas.ProjectListItem])
def list_projects(db: Session = Depends(get_db)):
    """Persistent project history — every project ever uploaded, newest first."""
    projects = db.query(Project).order_by(Project.created_at.desc()).all()
    result = []
    for p in projects:
        file_count = db.query(ProjectFile).filter(ProjectFile.project_id == p.id).count()
        result.append(schemas.ProjectListItem(
            project_id=p.id,
            name=p.name,
            tech_stack=[t for t in (p.tech_stack or "").split(",") if t],
            file_count=file_count,
            created_at=p.created_at.isoformat() if p.created_at else None,
        ))
    return result


@app.get("/api/projects/{project_id}/overview", response_model=schemas.OverviewResponse)
def get_overview(project_id: int, db: Session = Depends(get_db)):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(404, "Project not found.")
    files = db.query(ProjectFile).filter(ProjectFile.project_id == project_id).all()

    file_nodes = []
    files_for_summary = []
    for f in files:
        _, complexity, complexity_reason = _analyze_content(f.path, f.language, f.content or "")
        file_nodes.append(schemas.FileNode(
            path=f.path, is_dir=False, language=f.language, purpose=f.purpose,
            complexity=complexity, complexity_reason=complexity_reason,
        ))
        files_for_summary.append({"path": f.path})

    tech_stack = [t for t in project.tech_stack.split(",") if t]
    summary = generate_summary(project.name, tech_stack, files_for_summary)

    return schemas.OverviewResponse(
        project_id=project.id, name=project.name, tech_stack=tech_stack,
        file_count=len(files), summary=summary, files=file_nodes,
    )


@app.get("/api/projects/{project_id}/file", response_model=schemas.FileDetailResponse)
def get_file_detail(project_id: int, path: str, db: Session = Depends(get_db)):
    pf = (
        db.query(ProjectFile)
        .filter(ProjectFile.project_id == project_id, ProjectFile.path == path)
        .first()
    )
    if not pf:
        raise HTTPException(404, "File not found in this project.")
    if not pf.content:
        return schemas.FileDetailResponse(
            path=pf.path, language=pf.language, purpose=pf.purpose, content="",
            complexity="simple", complexity_reason="Binary, too large, or empty file.",
            explanations=[schemas.ExplanationLine(line=0, code="", explanation="This file is binary, too large, or empty, so there's nothing to line-explain — but here's why it's in your project: " + pf.purpose)],
        )
    language, explanations = explain_file(os.path.basename(pf.path), pf.content)
    complexity, complexity_reason = compute_complexity(language, pf.content, len(explanations))
    return schemas.FileDetailResponse(
        path=pf.path, language=language, purpose=pf.purpose, content=pf.content,
        complexity=complexity, complexity_reason=complexity_reason,
        explanations=[schemas.ExplanationLine(**e) for e in explanations],
    )


@app.get("/api/projects/{project_id}/graph", response_model=schemas.GraphResponse)
def get_dependency_graph(project_id: int, db: Session = Depends(get_db)):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(404, "Project not found.")
    files = db.query(ProjectFile).filter(ProjectFile.project_id == project_id).all()
    files_data = [{"path": f.path, "language": f.language, "content": f.content or ""} for f in files]
    graph = build_dependency_graph(files_data)
    return schemas.GraphResponse(**graph)


@app.get("/api/projects/{project_id}/quiz", response_model=schemas.QuizResponse)
def get_quiz(project_id: int, db: Session = Depends(get_db)):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(404, "Project not found.")
    files = db.query(ProjectFile).filter(ProjectFile.project_id == project_id).all()

    files_data = []
    for f in files:
        if not f.content:
            files_data.append({"path": f.path, "purpose": f.purpose, "explanations": []})
            continue
        _, explanations = explain_file(os.path.basename(f.path), f.content)
        files_data.append({"path": f.path, "purpose": f.purpose, "explanations": explanations})

    questions = generate_quiz(files_data)
    return schemas.QuizResponse(project_id=project.id, questions=[schemas.QuizQuestion(**q) for q in questions])


@app.get("/api/projects/{project_id}/export")
def export_cheatsheet(project_id: int, db: Session = Depends(get_db)):
    """Exports a Markdown cheat sheet of the whole project: summary + every file's
    purpose and line-by-line explanations. Open it in any Markdown viewer, or
    print it to PDF from your browser/editor."""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(404, "Project not found.")
    files = db.query(ProjectFile).filter(ProjectFile.project_id == project_id).order_by(ProjectFile.path).all()
    tech_stack = [t for t in project.tech_stack.split(",") if t]
    files_for_summary = [{"path": f.path} for f in files]
    summary = generate_summary(project.name, tech_stack, files_for_summary)

    lines = [f"# {project.name} — Code Explainer Cheat Sheet", "", summary, "", "---", ""]
    for f in files:
        lines.append(f"## `{f.path}`")
        lines.append("")
        lines.append(f"**Why this file exists:** {f.purpose}")
        lines.append("")
        if not f.content:
            lines.append("_Binary, too large, or empty file — no line-by-line explanation available._")
            lines.append("")
            continue
        _, explanations = explain_file(os.path.basename(f.path), f.content)
        complexity, complexity_reason = compute_complexity(f.language, f.content, len(explanations))
        lines.append(f"**Complexity:** {complexity} — {complexity_reason}")
        lines.append("")
        for e in explanations:
            code_txt = f"`{e['code']}`" if e.get("code") else ""
            line_txt = f"Line {e['line']}: " if e.get("line") else ""
            lines.append(f"- {line_txt}{code_txt} — {e['explanation']}")
        lines.append("")
        lines.append("---")
        lines.append("")

    markdown = "\n".join(lines)
    safe_name = "".join(c for c in project.name if c.isalnum() or c in ("-", "_")) or "project"
    return Response(
        content=markdown,
        media_type="text/markdown",
        headers={"Content-Disposition": f'attachment; filename="{safe_name}_cheatsheet.md"'},
    )


@app.delete("/api/projects/{project_id}")
def delete_project(project_id: int, db: Session = Depends(get_db)):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(404, "Project not found.")
    db.delete(project)
    db.commit()
    return {"ok": True}


@app.get("/api/health")
def health():
    return {"status": "ok"}
