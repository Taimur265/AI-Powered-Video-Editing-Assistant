from sqlalchemy import Column, String, ForeignKey, DateTime, JSON, Float, Integer, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
import enum
from ..core.database import Base


class AssetType(str, enum.Enum):
    BROLL = "broll"
    MUSIC = "music"
    SFX = "sfx"
    GRAPHIC = "graphic"
    TEXT = "text"
    ICON = "icon"
    TRANSITION = "transition"


class AssetSuggestion(Base):
    __tablename__ = "asset_suggestions"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id = Column(String, ForeignKey("projects.id"), nullable=False)

    # Position
    timeline_position = Column(Float, nullable=False)  # seconds
    duration = Column(Float, nullable=True)  # suggested duration

    asset_type = Column(String, nullable=False)

    # Suggested asset
    stock_asset_id = Column(String, ForeignKey("stock_assets.id"), nullable=True)

    # Search context
    search_terms = Column(JSON, default=list)
    context_text = Column(String, nullable=True)  # Transcript context

    relevance_score = Column(Float, default=0.5)  # 0-1

    is_accepted = Column(Boolean, default=False)

    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    project = relationship("Project", back_populates="asset_suggestions")
    stock_asset = relationship("StockAsset")


class StockAsset(Base):
    __tablename__ = "stock_assets"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))

    asset_type = Column(String, nullable=False)

    # Source
    source = Column(String, nullable=False)  # pexels, pixabay, freesound, etc.
    external_id = Column(String, nullable=True)  # ID from source API

    # URLs
    asset_url = Column(String, nullable=False)
    preview_url = Column(String, nullable=True)
    thumbnail_url = Column(String, nullable=True)

    # Metadata
    title = Column(String, nullable=True)
    description = Column(String, nullable=True)
    tags = Column(JSON, default=list)
    categories = Column(JSON, default=list)

    # For video/audio
    duration = Column(Float, nullable=True)

    # For images
    width = Column(Integer, nullable=True)
    height = Column(Integer, nullable=True)

    # License
    license_type = Column(String, default="free")
    attribution_required = Column(Boolean, default=False)
    attribution_text = Column(String, nullable=True)

    # Usage tracking
    usage_count = Column(Integer, default=0)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
