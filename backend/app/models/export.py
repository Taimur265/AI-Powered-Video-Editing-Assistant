from sqlalchemy import Column, String, ForeignKey, DateTime, JSON, Text
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
import enum
from ..core.database import Base


class ExportFormat(str, enum.Enum):
    MP4 = "mp4"
    MOV = "mov"
    PREMIERE_XML = "premiere_xml"
    DAVINCI_XML = "davinci_xml"
    FCPXML = "fcpxml"
    AAF = "aaf"


class ExportStatus(str, enum.Enum):
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class ExportJob(Base):
    __tablename__ = "export_jobs"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id = Column(String, ForeignKey("projects.id"), nullable=False)
    timeline_id = Column(String, ForeignKey("edit_timelines.id"), nullable=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)

    # Export settings
    export_format = Column(String, nullable=False)

    settings = Column(JSON, default=dict)
    # For video: {
    #   "resolution": "1920x1080",
    #   "fps": 30,
    #   "bitrate": "10M",
    #   "codec": "h264"
    # }
    # For NLE: {
    #   "include_assets": true,
    #   "include_proxies": false
    # }

    # Platform preset
    platform_preset = Column(String, nullable=True)  # youtube, tiktok, instagram, etc.

    # Status
    status = Column(String, default=ExportStatus.QUEUED)
    progress = Column(Float, default=0.0)  # 0-100

    # Output
    output_path = Column(String, nullable=True)
    output_size = Column(String, nullable=True)  # bytes

    # Errors
    error_message = Column(Text, nullable=True)
    error_log = Column(Text, nullable=True)

    # Timing
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    project = relationship("Project", back_populates="export_jobs")
