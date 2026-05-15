from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.dependencies.auth import get_current_user, require_admin
from app.models.user import User, UserRole
from app.schemas.project import ProjectCreate, ProjectUpdate
from app.services.project_service import (
    create_project,
    delete_project,
    get_project_or_404,
    list_projects,
    serialize_project,
    update_project,
)
from app.utils.responses import success_response


router = APIRouter()


@router.get("")
async def get_projects(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    search: str | None = Query(default=None),
    status_filter: str | None = Query(default=None, alias="status"),
):
    projects, total = await list_projects(db, current_user, page, page_size, search, status_filter)
    return success_response(
        "Projects retrieved successfully.",
        [serialize_project(project) for project in projects],
        {"page": page, "page_size": page_size, "total": total},
    )


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_new_project(
    payload: ProjectCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(require_admin)],
):
    project = await create_project(db, current_user, payload)
    return success_response("Project created successfully.", serialize_project(project))


@router.get("/{project_id}")
async def get_project_detail(
    project_id: int,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    project = await get_project_or_404(db, project_id)
    if current_user.role != UserRole.ADMIN and not any(member.user_id == current_user.id for member in project.members):
        from app.core.exceptions import AppException

        raise AppException(403, "You do not have access to this project.")
    return success_response("Project retrieved successfully.", serialize_project(project))


@router.put("/{project_id}")
async def update_existing_project(
    project_id: int,
    payload: ProjectUpdate,
    db: Annotated[AsyncSession, Depends(get_db)],
    _: Annotated[User, Depends(require_admin)],
):
    project = await update_project(db, project_id, payload)
    return success_response("Project updated successfully.", serialize_project(project))


@router.delete("/{project_id}")
async def remove_project(
    project_id: int,
    db: Annotated[AsyncSession, Depends(get_db)],
    _: Annotated[User, Depends(require_admin)],
):
    await delete_project(db, project_id)
    return success_response("Project deleted successfully.")
