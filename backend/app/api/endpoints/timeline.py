from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List

from ...core.database import get_db
from ...models.user import User
from ...models.project import Project
from ...models.timeline import EditTimeline, EditSuggestion
from ...schemas.timeline import (
    TimelineCreate, TimelineResponse, SuggestionResponse,
    SuggestionFeedback, RoughCutParams
)
from ..deps import get_current_user

router = APIRouter()


@router.post("/{project_id}/rough-cut", response_model=TimelineResponse)
async def generate_rough_cut(
    project_id: str,
    params: RoughCutParams,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Generate automated rough cut from analyzed footage."""
    # Verify project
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

    # Create new timeline
    timeline = EditTimeline(
        project_id=project_id,
        name="Rough Cut",
        created_by_id=current_user.id,
        timeline_data={"tracks": [], "duration": 0, "fps": 30}
    )
    db.add(timeline)
    await db.commit()
    await db.refresh(timeline)

    # Generate rough cut in background
    from ...services.rough_cut import generate_rough_cut_timeline
    background_tasks.add_task(
        generate_rough_cut_timeline,
        timeline.id,
        params.model_dump()
    )

    return timeline


@router.get("/{project_id}/timeline", response_model=List[TimelineResponse])
async def list_timelines(
    project_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List all timeline versions for a project."""
    result = await db.execute(
        select(EditTimeline)
        .where(EditTimeline.project_id == project_id)
        .order_by(EditTimeline.created_at.desc())
    )
    timelines = result.scalars().all()

    return timelines


@router.get("/{project_id}/timeline/{timeline_id}", response_model=TimelineResponse)
async def get_timeline(
    project_id: str,
    timeline_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get specific timeline version."""
    result = await db.execute(
        select(EditTimeline).where(
            EditTimeline.id == timeline_id,
            EditTimeline.project_id == project_id
        )
    )
    timeline = result.scalar_one_or_none()

    if not timeline:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Timeline not found"
        )

    return timeline


@router.put("/{project_id}/timeline/{timeline_id}", response_model=TimelineResponse)
async def update_timeline(
    project_id: str,
    timeline_id: str,
    timeline_data: dict,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update timeline data."""
    result = await db.execute(
        select(EditTimeline).where(
            EditTimeline.id == timeline_id,
            EditTimeline.project_id == project_id
        )
    )
    timeline = result.scalar_one_or_none()

    if not timeline:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Timeline not found"
        )

    # Create new version
    new_timeline = EditTimeline(
        project_id=project_id,
        name=timeline.name,
        version=timeline.version + 1,
        timeline_data=timeline_data,
        parent_version_id=timeline.id,
        created_by_id=current_user.id
    )
    db.add(new_timeline)
    await db.commit()
    await db.refresh(new_timeline)

    return new_timeline


@router.get("/{project_id}/suggestions", response_model=List[SuggestionResponse])
async def get_suggestions(
    project_id: str,
    status_filter: str = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get edit suggestions for a project."""
    query = select(EditSuggestion).where(EditSuggestion.project_id == project_id)

    if status_filter:
        query = query.where(EditSuggestion.status == status_filter)

    result = await db.execute(
        query.order_by(EditSuggestion.timeline_position)
    )
    suggestions = result.scalars().all()

    return suggestions


@router.put("/{project_id}/suggestions/{suggestion_id}", response_model=SuggestionResponse)
async def update_suggestion(
    project_id: str,
    suggestion_id: str,
    feedback: SuggestionFeedback,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Accept or reject a suggestion."""
    result = await db.execute(
        select(EditSuggestion).where(
            EditSuggestion.id == suggestion_id,
            EditSuggestion.project_id == project_id
        )
    )
    suggestion = result.scalar_one_or_none()

    if not suggestion:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Suggestion not found"
        )

    suggestion.status = feedback.status
    suggestion.user_feedback = feedback.feedback

    await db.commit()
    await db.refresh(suggestion)

    return suggestion
