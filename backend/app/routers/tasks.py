from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.dependencies.auth import get_current_user
from app.models.user import User, UserRole
from app.schemas.task import TaskCreate, TaskUpdate
from app.services.task_service import create_task, delete_task, list_tasks, serialize_task, update_task
from app.utils.responses import success_response


router = APIRouter()


@router.get("")
async def get_tasks(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    search: str | None = Query(default=None),
    status_filter: str | None = Query(default=None, alias="status"),
    priority: str | None = Query(default=None),
    project_id: int | None = Query(default=None),
):
    tasks, total = await list_tasks(db, current_user, page, page_size, search, status_filter, priority, project_id)
    return success_response(
        "Tasks retrieved successfully.",
        [serialize_task(task) for task in tasks],
        {"page": page, "page_size": page_size, "total": total},
    )


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_new_task(
    payload: TaskCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    if current_user.role != UserRole.ADMIN:
        from app.core.exceptions import AppException

        raise AppException(403, "Admin access required.")
    task = await create_task(db, current_user, payload)
    return success_response("Task created successfully.", serialize_task(task))


@router.put("/{task_id}")
async def update_existing_task(
    task_id: int,
    payload: TaskUpdate,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    task = await update_task(db, current_user, task_id, payload)
    return success_response("Task updated successfully.", serialize_task(task))


@router.delete("/{task_id}")
async def remove_task(
    task_id: int,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    if current_user.role != UserRole.ADMIN:
        from app.core.exceptions import AppException

        raise AppException(403, "Admin access required.")
    await delete_task(db, task_id)
    return success_response("Task deleted successfully.")
