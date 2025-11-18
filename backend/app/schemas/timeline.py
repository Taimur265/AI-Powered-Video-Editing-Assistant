from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class TimelineCreate(BaseModel):
    project_id: str
    name: Optional[str] = None
    timeline_data: Optional[Dict[str, Any]] = None


class TimelineUpdate(BaseModel):
    name: Optional[str] = None
    timeline_data: Optional[Dict[str, Any]] = None


class TimelineResponse(BaseModel):
    id: str
    project_id: str
    version: int
    name: Optional[str]
    timeline_data: Dict[str, Any]
    total_duration: Optional[float]
    parent_version_id: Optional[str]
    created_by_id: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class ClipData(BaseModel):
    id: str
    source_id: str
    track_id: str
    start_time: float
    end_time: float
    in_point: float
    out_point: float
    effects: List[Dict[str, Any]] = []
    transitions: Dict[str, Any] = {}


class SuggestionResponse(BaseModel):
    id: str
    project_id: str
    suggestion_type: str
    timeline_position: float
    details: Dict[str, Any]
    reasoning: Optional[str]
    confidence_score: float
    status: str
    user_feedback: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class SuggestionFeedback(BaseModel):
    status: str  # accepted, rejected
    feedback: Optional[str] = None


class RoughCutParams(BaseModel):
    remove_silences: bool = True
    silence_threshold: float = 0.5  # seconds
    remove_filler_words: bool = True
    select_best_takes: bool = True
    target_duration: Optional[float] = None  # seconds
    pacing: str = "medium"  # slow, medium, fast
