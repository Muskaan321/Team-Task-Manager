from datetime import datetime

from pydantic import BaseModel, Field, field_validator

from app.models.task import TaskPriority, TaskStatus
from app.schemas.common import ORMModel
from app.schemas.user import UserSummary


class TaskCreate(BaseModel):
    title: str = Field(..., min_length=2, max_length=180)
    description: str | None = Field(default=None, max_length=3000)
    priority: TaskPriority = TaskPriority.MEDIUM
    status: TaskStatus = TaskStatus.TODO
    due_date: datetime | None = None
    assigned_to_id: int | None = None
    project_id: int

    @field_validator("due_date")
    @classmethod
    def validate_due_date(cls, value: datetime | None) -> datetime | None:
        if value and value.year < 2000:
            raise ValueError("Due date must be a valid future-oriented date.")
        return value


class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=2, max_length=180)
    description: str | None = Field(default=None, max_length=3000)
    priority: TaskPriority | None = None
    status: TaskStatus | None = None
    due_date: datetime | None = None
    assigned_to_id: int | None = None
    project_id: int | None = None


class TaskRead(ORMModel):
    id: int
    title: str
    description: str | None
    priority: TaskPriority
    status: TaskStatus
    due_date: datetime | None
    created_at: datetime
    updated_at: datetime
    assigned_to: UserSummary | None
    created_by: UserSummary
    project_id: int
    project_name: str
