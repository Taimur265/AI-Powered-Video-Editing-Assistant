from sqlalchemy import Column, String, ForeignKey, DateTime, JSON, Float, Integer, Boolean, Text
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
import enum
from ..core.database import Base


class AnalysisStatus(str, enum.Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"


class SegmentType(str, enum.Enum):
    SPEECH = "speech"
    SILENCE = "silence"
    ACTION = "action"
    MUSIC = "music"
    NOISE = "noise"
    FILLER = "filler"


class SourceFootage(Base):
    __tablename__ = "source_footage"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id = Column(String, ForeignKey("projects.id"), nullable=False)

    # File info
    original_filename = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    file_size = Column(Integer, nullable=True)

    # Video properties
    duration = Column(Float, nullable=True)  # seconds
    resolution_width = Column(Integer, nullable=True)
    resolution_height = Column(Integer, nullable=True)
    fps = Column(Float, nullable=True)
    codec = Column(String, nullable=True)

    # Audio properties
    audio_tracks = Column(Integer, default=1)
    audio_sample_rate = Column(Integer, nullable=True)
    audio_channels = Column(Integer, nullable=True)

    # Analysis
    analysis_status = Column(String, default=AnalysisStatus.PENDING)
    analysis_progress = Column(Float, default=0.0)  # 0-100
    analysis_results = Column(JSON, default=dict)

    # Proxy
    proxy_path = Column(String, nullable=True)
    thumbnail_path = Column(String, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    project = relationship("Project", back_populates="source_footage")
    segments = relationship("AnalyzedSegment", back_populates="footage", cascade="all, delete-orphan")


class AnalyzedSegment(Base):
    __tablename__ = "analyzed_segments"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    footage_id = Column(String, ForeignKey("source_footage.id"), nullable=False)

    # Timing
    start_time = Column(Float, nullable=False)  # seconds
    end_time = Column(Float, nullable=False)  # seconds
    duration = Column(Float, nullable=False)  # seconds

    # Classification
    segment_type = Column(String, default=SegmentType.SPEECH)

    # Speaker identification
    speaker_id = Column(String, nullable=True)
    speaker_confidence = Column(Float, nullable=True)

    # Quality scores (0-100)
    audio_quality_score = Column(Float, nullable=True)
    visual_quality_score = Column(Float, nullable=True)
    overall_score = Column(Float, nullable=True)

    # Transcript
    transcript_text = Column(Text, nullable=True)
    transcript_confidence = Column(Float, nullable=True)

    # Filler words
    filler_words = Column(JSON, default=list)  # [{word: "um", timestamp: 1.5}, ...]
    filler_word_count = Column(Integer, default=0)

    # Selection
    is_selected = Column(Boolean, default=True)  # For rough cut
    is_best_take = Column(Boolean, default=False)  # Among duplicate takes

    # Notes
    notes = Column(Text, nullable=True)

    # Additional metadata
    metadata = Column(JSON, default=dict)

    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    footage = relationship("SourceFootage", back_populates="segments")
