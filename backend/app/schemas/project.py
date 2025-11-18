from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class ProjectCreate(BaseModel):
    name: str
    description: Optional[str] = None
    style_profile_id: Optional[str] = None


class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    style_profile_id: Optional[str] = None
    export_settings: Optional[Dict[str, Any]] = None


class ProjectResponse(BaseModel):
    id: str
    name: str
    description: Optional[str]
    creator_id: str
    style_profile_id: Optional[str]
    status: str
    export_settings: Dict[str, Any]
    total_duration: Optional[str]
    output_duration: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ProjectList(BaseModel):
    projects: List[ProjectResponse]
    total: int
    page: int
    page_size: int


class ProjectWithDetails(ProjectResponse):
    footage_count: int = 0
    collaborator_count: int = 0
    suggestion_count: int = 0
