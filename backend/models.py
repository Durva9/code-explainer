from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime, func
from sqlalchemy.orm import relationship
from database import Base


class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    tech_stack = Column(String(500), default="")
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    files = relationship("ProjectFile", back_populates="project", cascade="all, delete-orphan")


class ProjectFile(Base):
    __tablename__ = "project_files"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    path = Column(String(1000), nullable=False)
    language = Column(String(50), default="text")
    purpose = Column(Text, default="")
    size_bytes = Column(Integer, default=0)
    content = Column(Text, default="")

    project = relationship("Project", back_populates="files")
