from sqlalchemy import Column, String, ForeignKey, DateTime, JSON, Float
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from ..core.database import Base


class StyleProfile(Base):
    __tablename__ = "style_profiles"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    creator_id = Column(String, ForeignKey("users.id"), nullable=False)

    name = Column(String, nullable=False)
    description = Column(String, nullable=True)

    # Transition preferences
    transition_preferences = Column(JSON, default=dict)
    # {
    #   "preferred_transitions": ["cut", "cross_dissolve"],
    #   "transition_frequency": 0.3,  # transitions per minute
    #   "avg_transition_duration": 0.5
    # }

    # Pacing
    pacing_metrics = Column(JSON, default=dict)
    # {
    #   "avg_clip_duration": 3.5,
    #   "cuts_per_minute": 15,
    #   "silence_tolerance": 0.3,  # max silence in seconds
    #   "speech_density": 0.8  # ratio of speech to total duration
    # }

    # Text styling
    text_preferences = Column(JSON, default=dict)
    # {
    #   "font_family": "Montserrat",
    #   "font_weight": "bold",
    #   "text_position": "lower_third",
    #   "animation_style": "fade"
    # }

    # Music preferences
    music_preferences = Column(JSON, default=dict)
    # {
    #   "genres": ["electronic", "ambient"],
    #   "energy_level": 0.6,
    #   "uses_music": true,
    #   "music_volume": 0.3
    # }

    # Color grading
    color_preferences = Column(JSON, default=dict)
    # {
    #   "style": "warm",
    #   "contrast": 1.1,
    #   "saturation": 1.0
    # }

    # Training data
    training_projects = Column(JSON, default=list)  # List of project IDs used for training
    training_samples = Column(Integer, default=0)

    # Confidence
    confidence_score = Column(Float, default=0.0)  # 0-1, increases with more training

    is_default = Column(Boolean, default=False)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    creator = relationship("User", back_populates="style_profiles")
    projects = relationship("Project", back_populates="style_profile")


from sqlalchemy import Boolean
