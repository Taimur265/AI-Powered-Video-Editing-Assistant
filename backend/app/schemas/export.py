from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime


class ExportCreate(BaseModel):
    project_id: str
    timeline_id: Optional[str] = None
    export_format: str  # mp4, mov, premiere_xml, davinci_xml, fcpxml, aaf
    settings: Dict[str, Any] = {}
    platform_preset: Optional[str] = None  # youtube, tiktok, instagram


class ExportResponse(BaseModel):
    id: str
    project_id: str
    timeline_id: Optional[str]
    user_id: str
    export_format: str
    settings: Dict[str, Any]
    platform_preset: Optional[str]
    status: str
    progress: float
    output_path: Optional[str]
    output_size: Optional[str]
    error_message: Optional[str]
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    created_at: datetime

    class Config:
        from_attributes = True


class ExportPreset(BaseModel):
    name: str
    platform: str
    format: str
    settings: Dict[str, Any]
    description: str


class PlatformPresets(BaseModel):
    presets: list[ExportPreset] = [
        ExportPreset(
            name="YouTube 1080p",
            platform="youtube",
            format="mp4",
            settings={
                "resolution": "1920x1080",
                "fps": 30,
                "bitrate": "10M",
                "codec": "h264",
                "audio_bitrate": "320k"
            },
            description="Optimized for YouTube HD uploads"
        ),
        ExportPreset(
            name="YouTube 4K",
            platform="youtube",
            format="mp4",
            settings={
                "resolution": "3840x2160",
                "fps": 30,
                "bitrate": "35M",
                "codec": "h264",
                "audio_bitrate": "320k"
            },
            description="Optimized for YouTube 4K uploads"
        ),
        ExportPreset(
            name="TikTok",
            platform="tiktok",
            format="mp4",
            settings={
                "resolution": "1080x1920",
                "fps": 30,
                "bitrate": "6M",
                "codec": "h264",
                "audio_bitrate": "256k"
            },
            description="Vertical format for TikTok"
        ),
        ExportPreset(
            name="Instagram Reels",
            platform="instagram",
            format="mp4",
            settings={
                "resolution": "1080x1920",
                "fps": 30,
                "bitrate": "6M",
                "codec": "h264",
                "audio_bitrate": "256k"
            },
            description="Vertical format for Instagram Reels"
        ),
        ExportPreset(
            name="Instagram Feed",
            platform="instagram",
            format="mp4",
            settings={
                "resolution": "1080x1080",
                "fps": 30,
                "bitrate": "5M",
                "codec": "h264",
                "audio_bitrate": "256k"
            },
            description="Square format for Instagram feed"
        )
    ]
