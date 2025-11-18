from sqlalchemy import Column, String, Boolean, DateTime, Integer
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from ..core.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)
    is_superuser = Column(Boolean, default=False)

    # Subscription
    subscription_tier = Column(String, default="free")  # free, pro, agency
    monthly_project_limit = Column(Integer, default=3)
    monthly_export_limit = Column(Integer, default=5)
    projects_used = Column(Integer, default=0)
    exports_used = Column(Integer, default=0)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    projects = relationship("Project", back_populates="creator", cascade="all, delete-orphan")
    style_profiles = relationship("StyleProfile", back_populates="creator", cascade="all, delete-orphan")
    comments = relationship("CollaborationComment", back_populates="commenter", cascade="all, delete-orphan")
