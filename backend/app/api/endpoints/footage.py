from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
import os
import uuid
import aiofiles

from ...core.database import get_db
from ...core.config import settings
from ...models.user import User
from ...models.project import Project
from ...models.footage import SourceFootage, AnalyzedSegment, AnalysisStatus as AnalysisStatusEnum
from ...schemas.footage import FootageResponse, SegmentResponse, AnalysisStatus, TranscriptResponse, QualityReport
from ..deps import get_current_user

router = APIRouter()


@router.post("/{project_id}/upload", response_model=FootageResponse)
async def upload_footage(
    project_id: str,
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Upload source footage to a project."""
    # Verify project ownership
    result = await db.execute(
        select(Project).where(
            Project.id == project_id,
            Project.creator_id == current_user.id
        )
    )
    project = result.scalar_one_or_none()

    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )

    # Create upload directory
    upload_dir = os.path.join(settings.UPLOAD_DIR, project_id)
    os.makedirs(upload_dir, exist_ok=True)

    # Save file
    file_id = str(uuid.uuid4())
    file_ext = os.path.splitext(file.filename)[1]
    file_path = os.path.join(upload_dir, f"{file_id}{file_ext}")

    async with aiofiles.open(file_path, 'wb') as f:
        content = await file.read()
        await f.write(content)

    # Create footage record
    footage = SourceFootage(
        project_id=project_id,
        original_filename=file.filename,
        file_path=file_path,
        file_size=len(content),
        analysis_status=AnalysisStatusEnum.PENDING
    )
    db.add(footage)

    # Update project status
    project.status = "uploading"

    await db.commit()
    await db.refresh(footage)

    # Start analysis in background
    from ...services.video_analysis import analyze_footage
    background_tasks.add_task(analyze_footage, footage.id)

    return footage


@router.get("/{project_id}/footage", response_model=List[FootageResponse])
async def list_footage(
    project_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List all footage in a project."""
    # Verify project ownership
    result = await db.execute(
        select(Project).where(
            Project.id == project_id,
            Project.creator_id == current_user.id
        )
    )
    if not result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )

    # Get footage
    result = await db.execute(
        select(SourceFootage)
        .where(SourceFootage.project_id == project_id)
        .order_by(SourceFootage.created_at)
    )
    footage_list = result.scalars().all()

    return footage_list


@router.get("/{project_id}/footage/{footage_id}/status", response_model=AnalysisStatus)
async def get_analysis_status(
    project_id: str,
    footage_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get footage analysis status."""
    result = await db.execute(
        select(SourceFootage).where(
            SourceFootage.id == footage_id,
            SourceFootage.project_id == project_id
        )
    )
    footage = result.scalar_one_or_none()

    if not footage:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Footage not found"
        )

    # Get segment count
    segment_result = await db.execute(
        select(AnalyzedSegment).where(AnalyzedSegment.footage_id == footage_id)
    )
    segments = segment_result.scalars().all()

    return AnalysisStatus(
        footage_id=footage_id,
        status=footage.analysis_status,
        progress=footage.analysis_progress,
        segments_found=len(segments),
        duration_analyzed=footage.duration or 0
    )


@router.get("/{project_id}/footage/{footage_id}/segments", response_model=List[SegmentResponse])
async def get_segments(
    project_id: str,
    footage_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get analyzed segments for footage."""
    result = await db.execute(
        select(AnalyzedSegment)
        .where(AnalyzedSegment.footage_id == footage_id)
        .order_by(AnalyzedSegment.start_time)
    )
    segments = result.scalars().all()

    return segments


@router.get("/{project_id}/footage/{footage_id}/transcript", response_model=TranscriptResponse)
async def get_transcript(
    project_id: str,
    footage_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get full transcript for footage."""
    result = await db.execute(
        select(SourceFootage).where(SourceFootage.id == footage_id)
    )
    footage = result.scalar_one_or_none()

    if not footage:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Footage not found"
        )

    # Get all speech segments
    result = await db.execute(
        select(AnalyzedSegment)
        .where(
            AnalyzedSegment.footage_id == footage_id,
            AnalyzedSegment.segment_type == "speech"
        )
        .order_by(AnalyzedSegment.start_time)
    )
    segments = result.scalars().all()

    # Compile transcript
    full_text = " ".join([s.transcript_text for s in segments if s.transcript_text])
    all_filler_words = []
    for s in segments:
        all_filler_words.extend(s.filler_words or [])

    return TranscriptResponse(
        footage_id=footage_id,
        full_text=full_text,
        segments=[{
            "start_time": s.start_time,
            "end_time": s.end_time,
            "text": s.transcript_text,
            "speaker_id": s.speaker_id
        } for s in segments],
        filler_words=all_filler_words,
        word_count=len(full_text.split()),
        duration=footage.duration or 0
    )


@router.post("/{project_id}/footage/{footage_id}/analyze")
async def start_analysis(
    project_id: str,
    footage_id: str,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Start or restart footage analysis."""
    result = await db.execute(
        select(SourceFootage).where(
            SourceFootage.id == footage_id,
            SourceFootage.project_id == project_id
        )
    )
    footage = result.scalar_one_or_none()

    if not footage:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Footage not found"
        )

    # Reset analysis status
    footage.analysis_status = AnalysisStatusEnum.PENDING
    footage.analysis_progress = 0
    await db.commit()

    # Start analysis
    from ...services.video_analysis import analyze_footage
    background_tasks.add_task(analyze_footage, footage_id)

    return {"message": "Analysis started", "footage_id": footage_id}
