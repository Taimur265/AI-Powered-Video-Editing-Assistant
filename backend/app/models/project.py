from sqlalchemy import Column, String, ForeignKey, DateTime, JSON, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
import enum
from ..core.database import Base


class ProjectStatus(str, enum.Enum):
    CREATED = "created"
    UPLOADING = "uploading"
    ANALYZING = "analyzing"
    READY = "ready"
    PROCESSING = "processing"
    COMPLETED = "completed"
    ERROR = "error"


class Project(Base):
    __tablename__ = "projects"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String, nullable=False)
    description = Column(String, nullable=True)

    creator_id = Column(String, ForeignKey("users.id"), nullable=False)
    style_profile_id = Column(String, ForeignKey("style_profiles.id"), nullable=True)

    status = Column(String, default=ProjectStatus.CREATED)

    # Export settings
    export_settings = Column(JSON, default=dict)

    # Project metadata
    total_duration = Column(String, nullable=True)  # Total footage duration
    output_duration = Column(String, nullable=True)  # Rough cut duration

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    creator = relationship("User", back_populates="projects")
    style_profile = relationship("StyleProfile", back_populates="projects")
    source_footage = relationship("SourceFootage", back_populates="project", cascade="all, delete-orphan")
    timelines = relationship("EditTimeline", back_populates="project", cascade="all, delete-orphan")
    suggestions = relationship("EditSuggestion", back_populates="project", cascade="all, delete-orphan")
    asset_suggestions = relationship("AssetSuggestion", back_populates="project", cascade="all, delete-orphan")
    collaborators = relationship("ProjectCollaborator", back_populates="project", cascade="all, delete-orphan")
    comments = relationship("CollaborationComment", back_populates="project", cascade="all, delete-orphan")
    export_jobs = relationship("ExportJob", back_populates="project", cascade="all, delete-orphan")
