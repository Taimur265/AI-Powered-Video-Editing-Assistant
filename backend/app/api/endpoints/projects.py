from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import List

from ...core.database import get_db
from ...models.user import User
from ...models.project import Project
from ...schemas.project import ProjectCreate, ProjectUpdate, ProjectResponse, ProjectList
from ..deps import get_current_user

router = APIRouter()


@router.post("", response_model=ProjectResponse)
async def create_project(
    project_data: ProjectCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new project."""
    # Check project limit
    if current_user.projects_used >= current_user.monthly_project_limit:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Monthly project limit reached"
        )

    project = Project(
        name=project_data.name,
        description=project_data.description,
        creator_id=current_user.id,
        style_profile_id=project_data.style_profile_id
    )
    db.add(project)

    # Update user's project count
    current_user.projects_used += 1

    await db.commit()
    await db.refresh(project)

    return project


@router.get("", response_model=ProjectList)
async def list_projects(
    page: int = 1,
    page_size: int = 20,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List user's projects."""
    offset = (page - 1) * page_size

    # Get total count
    count_result = await db.execute(
        select(func.count(Project.id)).where(Project.creator_id == current_user.id)
    )
    total = count_result.scalar()

    # Get projects
    result = await db.execute(
        select(Project)
        .where(Project.creator_id == current_user.id)
        .order_by(Project.updated_at.desc())
        .offset(offset)
        .limit(page_size)
    )
    projects = result.scalars().all()

    return ProjectList(
        projects=projects,
        total=total,
        page=page,
        page_size=page_size
    )


@router.get("/{project_id}", response_model=ProjectResponse)
async def get_project(
    project_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get project details."""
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

    return project


@router.put("/{project_id}", response_model=ProjectResponse)
async def update_project(
    project_id: str,
    project_data: ProjectUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update project settings."""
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

    # Update fields
    if project_data.name is not None:
        project.name = project_data.name
    if project_data.description is not None:
        project.description = project_data.description
    if project_data.style_profile_id is not None:
        project.style_profile_id = project_data.style_profile_id
    if project_data.export_settings is not None:
        project.export_settings = project_data.export_settings

    await db.commit()
    await db.refresh(project)

    return project


@router.delete("/{project_id}")
async def delete_project(
    project_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete a project."""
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

    await db.delete(project)
    await db.commit()

    return {"message": "Project deleted successfully"}
