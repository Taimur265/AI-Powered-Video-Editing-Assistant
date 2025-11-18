from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class FootageUpload(BaseModel):
    project_id: str
    original_filename: str


class FootageResponse(BaseModel):
    id: str
    project_id: str
    original_filename: str
    file_path: str
    file_size: Optional[int]
    duration: Optional[float]
    resolution_width: Optional[int]
    resolution_height: Optional[int]
    fps: Optional[float]
    codec: Optional[str]
    audio_tracks: int
    analysis_status: str
    analysis_progress: float
    thumbnail_path: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class SegmentResponse(BaseModel):
    id: str
    footage_id: str
    start_time: float
    end_time: float
    duration: float
    segment_type: str
    speaker_id: Optional[str]
    audio_quality_score: Optional[float]
    visual_quality_score: Optional[float]
    overall_score: Optional[float]
    transcript_text: Optional[str]
    filler_words: List[Dict[str, Any]]
    filler_word_count: int
    is_selected: bool
    is_best_take: bool
    notes: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class AnalysisStatus(BaseModel):
    footage_id: str
    status: str
    progress: float
    segments_found: int = 0
    duration_analyzed: float = 0
    errors: List[str] = []


class TranscriptResponse(BaseModel):
    footage_id: str
    full_text: str
    segments: List[Dict[str, Any]]
    filler_words: List[Dict[str, Any]]
    word_count: int
    duration: float


class QualityReport(BaseModel):
    footage_id: str
    overall_score: float
    audio_score: float
    video_score: float
    issues: List[Dict[str, Any]]
    recommendations: List[str]
