from sqlalchemy import Column, String, ForeignKey, DateTime, JSON, Float, Integer, Text
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
import enum
from ..core.database import Base


class SuggestionType(str, enum.Enum):
    CUT = "cut"
    INSERT = "insert"
    TRANSITION = "transition"
    SPEED_CHANGE = "speed_change"
    AUDIO_ADJUST = "audio_adjust"
    COLOR_CORRECT = "color_correct"
    TEXT_OVERLAY = "text_overlay"
    BROLL = "broll"


class SuggestionStatus(str, enum.Enum):
    PENDING = "pending"
    ACCEPTED = "accepted"
    REJECTED = "rejected"


class EditTimeline(Base):
    __tablename__ = "edit_timelines"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id = Column(String, ForeignKey("projects.id"), nullable=False)

    version = Column(Integer, default=1)
    name = Column(String, nullable=True)  # e.g., "Rough Cut v1", "Final"

    # Timeline data structure
    timeline_data = Column(JSON, default=dict)
    # Structure: {
    #   "tracks": [
    #     {
    #       "id": "track_1",
    #       "type": "video",
    #       "clips": [
    #         {
    #           "id": "clip_1",
    #           "source_id": "footage_id",
    #           "start_time": 0,
    #           "end_time": 10,
    #           "in_point": 5,
    #           "out_point": 15,
    #           "effects": [],
    #           "transitions": {}
    #         }
    #       ]
    #     }
    #   ],
    #   "duration": 120,
    #   "fps": 30
    # }

    # Duration
    total_duration = Column(Float, nullable=True)

    # Version control
    parent_version_id = Column(String, ForeignKey("edit_timelines.id"), nullable=True)
    created_by_id = Column(String, ForeignKey("users.id"), nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    project = relationship("Project", back_populates="timelines")


class EditSuggestion(Base):
    __tablename__ = "edit_suggestions"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id = Column(String, ForeignKey("projects.id"), nullable=False)

    suggestion_type = Column(String, nullable=False)

    # Position in timeline
    timeline_position = Column(Float, nullable=False)  # seconds

    # Suggestion details
    details = Column(JSON, default=dict)
    # For cuts: {"action": "remove", "start": 10.5, "end": 12.3}
    # For inserts: {"asset_type": "broll", "suggested_asset": "asset_id"}
    # For transitions: {"type": "cross_dissolve", "duration": 0.5}

    reasoning = Column(Text, nullable=True)
    confidence_score = Column(Float, default=0.5)  # 0-1

    status = Column(String, default=SuggestionStatus.PENDING)

    # Feedback for learning
    user_feedback = Column(Text, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    resolved_at = Column(DateTime, nullable=True)

    # Relationships
    project = relationship("Project", back_populates="suggestions")
