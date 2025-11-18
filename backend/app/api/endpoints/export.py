from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
import os

from ...core.database import get_db
from ...models.user import User
from ...models.project import Project
from ...models.export import ExportJob, ExportStatus as ExportStatusEnum
from ...schemas.export import ExportCreate, ExportResponse, PlatformPresets
from ..deps import get_current_user

router = APIRouter()


@router.post("", response_model=ExportResponse)
async def create_export(
    export_data: ExportCreate,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Start an export job."""
    # Verify project
    result = await db.execute(
        select(Project).where(
            Project.id == export_data.project_id,
            Project.creator_id == current_user.id
        )
    )
    project = result.scalar_one_or_none()

    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )

    # Check export limit
    if current_user.exports_used >= current_user.monthly_export_limit:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Monthly export limit reached"
        )

    # Create export job
    export_job = ExportJob(
        project_id=export_data.project_id,
        timeline_id=export_data.timeline_id,
        user_id=current_user.id,
        export_format=export_data.export_format,
        settings=export_data.settings,
        platform_preset=export_data.platform_preset,
        status=ExportStatusEnum.QUEUED
    )
    db.add(export_job)

    # Update export count
    current_user.exports_used += 1

    await db.commit()
    await db.refresh(export_job)

    # Start export in background
    from ...services.export import process_export
    background_tasks.add_task(process_export, export_job.id)

    return export_job


@router.get("/{export_id}", response_model=ExportResponse)
async def get_export_status(
    export_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get export job status."""
    result = await db.execute(
        select(ExportJob).where(
            ExportJob.id == export_id,
            ExportJob.user_id == current_user.id
        )
    )
    export_job = result.scalar_one_or_none()

    if not export_job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Export job not found"
        )

    return export_job


@router.get("/{export_id}/download")
async def download_export(
    export_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Download completed export."""
    result = await db.execute(
        select(ExportJob).where(
            ExportJob.id == export_id,
            ExportJob.user_id == current_user.id
        )
    )
    export_job = result.scalar_one_or_none()

    if not export_job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Export job not found"
        )

    if export_job.status != ExportStatusEnum.COMPLETED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Export not completed yet"
        )

    if not export_job.output_path or not os.path.exists(export_job.output_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Export file not found"
        )

    return FileResponse(
        export_job.output_path,
        filename=os.path.basename(export_job.output_path)
    )


@router.get("/presets/list", response_model=PlatformPresets)
async def list_presets():
    """Get available export presets."""
    return PlatformPresets()


@router.get("/project/{project_id}", response_model=List[ExportResponse])
async def list_project_exports(
    project_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List all exports for a project."""
    result = await db.execute(
        select(ExportJob)
        .where(
            ExportJob.project_id == project_id,
            ExportJob.user_id == current_user.id
        )
        .order_by(ExportJob.created_at.desc())
    )
    exports = result.scalars().all()

    return exports
