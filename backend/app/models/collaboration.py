from sqlalchemy import Column, String, ForeignKey, DateTime, Boolean, Text, Float
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
import enum
from ..core.database import Base


class CollaboratorRole(str, enum.Enum):
    VIEWER = "viewer"
    EDITOR = "editor"
    ADMIN = "admin"


class ProjectCollaborator(Base):
    __tablename__ = "project_collaborators"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id = Column(String, ForeignKey("projects.id"), nullable=False)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)

    role = Column(String, default=CollaboratorRole.VIEWER)

    # Permissions
    can_edit = Column(Boolean, default=False)
    can_export = Column(Boolean, default=False)
    can_comment = Column(Boolean, default=True)
    can_invite = Column(Boolean, default=False)

    invited_by_id = Column(String, ForeignKey("users.id"), nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    project = relationship("Project", back_populates="collaborators")


class CollaborationComment(Base):
    __tablename__ = "collaboration_comments"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id = Column(String, ForeignKey("projects.id"), nullable=False)
    commenter_id = Column(String, ForeignKey("users.id"), nullable=False)

    # Position
    timeline_position = Column(Float, nullable=True)  # seconds, null for general comments

    # Content
    comment_text = Column(Text, nullable=False)

    # Thread
    parent_comment_id = Column(String, ForeignKey("collaboration_comments.id"), nullable=True)

    # Status
    is_resolved = Column(Boolean, default=False)
    resolved_by_id = Column(String, ForeignKey("users.id"), nullable=True)
    resolved_at = Column(DateTime, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    project = relationship("Project", back_populates="comments")
    commenter = relationship("User", back_populates="comments", foreign_keys=[commenter_id])
