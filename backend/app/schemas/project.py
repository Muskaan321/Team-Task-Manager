from datetime import datetime

from pydantic import BaseModel, Field

from app.models.project import ProjectStatus
from app.schemas.common import ORMModel
from app.schemas.user import UserSummary


class ProjectCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=180)
    description: str | None = Field(default=None, max_length=2000)
    status: ProjectStatus = ProjectStatus.ACTIVE
    member_ids: list[int] = Field(default_factory=list)


class ProjectUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=180)
    description: str | None = Field(default=None, max_length=2000)
    status: ProjectStatus | None = None
    member_ids: list[int] | None = None


class ProjectRead(ORMModel):
    id: int
    name: str
    description: str | None
    status: ProjectStatus
    created_at: datetime
    updated_at: datetime
    created_by: UserSummary
    members: list[UserSummary]
    task_count: int
