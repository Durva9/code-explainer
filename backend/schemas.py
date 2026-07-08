from pydantic import BaseModel
from typing import List, Optional


class FileNode(BaseModel):
    path: str
    is_dir: bool
    language: Optional[str] = None
    purpose: Optional[str] = None
    complexity: Optional[str] = None
    complexity_reason: Optional[str] = None


class UploadResponse(BaseModel):
    project_id: int
    name: str
    tech_stack: List[str]
    files: List[FileNode]


class ExplanationLine(BaseModel):
    line: int
    code: str
    explanation: str


class FileDetailResponse(BaseModel):
    path: str
    language: str
    purpose: str
    content: str
    complexity: str
    complexity_reason: str
    explanations: List[ExplanationLine]


class OverviewResponse(BaseModel):
    project_id: int
    name: str
    tech_stack: List[str]
    file_count: int
    summary: str
    files: List[FileNode]


class ProjectListItem(BaseModel):
    project_id: int
    name: str
    tech_stack: List[str]
    file_count: int
    created_at: Optional[str] = None


class QuizQuestion(BaseModel):
    type: str
    file: str
    question: str
    answer: str


class QuizResponse(BaseModel):
    project_id: int
    questions: List[QuizQuestion]


class GraphResponse(BaseModel):
    nodes: List[str]
    edges: List[dict]

