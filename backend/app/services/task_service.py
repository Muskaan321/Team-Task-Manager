from datetime import UTC, datetime

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.core.exceptions import AppException
from app.models.task import Task, TaskStatus
from app.models.user import User, UserRole
from app.schemas.task import TaskCreate, TaskUpdate
from app.schemas.user import UserSummary
from app.services.project_service import validate_project_assignment


async def get_task_or_404(db: AsyncSession, task_id: int) -> Task:
    task = await db.scalar(
        select(Task)
        .where(Task.id == task_id)
        .options(joinedload(Task.assigned_to), joinedload(Task.created_by), joinedload(Task.project))
    )
    if not task:
        raise AppException(404, "Task not found.")
    return task


async def list_tasks(
    db: AsyncSession,
    current_user: User,
    page: int,
    page_size: int,
    search: str | None,
    status: str | None,
    priority: str | None,
    project_id: int | None,
) -> tuple[list[Task], int]:
    stmt = (
        select(Task)
        .options(joinedload(Task.assigned_to), joinedload(Task.created_by), joinedload(Task.project))
        .order_by(Task.updated_at.desc())
    )
    count_stmt = select(func.count(Task.id))

    if current_user.role == UserRole.MEMBER:
        stmt = stmt.where(Task.assigned_to_id == current_user.id)
        count_stmt = count_stmt.where(Task.assigned_to_id == current_user.id)

    if search:
        predicate = or_(Task.title.ilike(f"%{search}%"), Task.description.ilike(f"%{search}%"))
        stmt = stmt.where(predicate)
        count_stmt = count_stmt.where(predicate)
    if status:
        stmt = stmt.where(Task.status == status)
        count_stmt = count_stmt.where(Task.status == status)
    if priority:
        stmt = stmt.where(Task.priority == priority)
        count_stmt = count_stmt.where(Task.priority == priority)
    if project_id:
        stmt = stmt.where(Task.project_id == project_id)
        count_stmt = count_stmt.where(Task.project_id == project_id)

    total = await db.scalar(count_stmt) or 0
    tasks = list((await db.scalars(stmt.offset((page - 1) * page_size).limit(page_size))).unique().all())
    return tasks, total


async def create_task(db: AsyncSession, current_user: User, payload: TaskCreate) -> Task:
    await validate_project_assignment(db, payload.project_id, payload.assigned_to_id)
    task = Task(**payload.model_dump(), created_by_id=current_user.id)
    if task.due_date and task.due_date < datetime.now(UTC):
        task.status = TaskStatus.OVERDUE
    db.add(task)
    await db.commit()
    return await get_task_or_404(db, task.id)


async def update_task(db: AsyncSession, current_user: User, task_id: int, payload: TaskUpdate) -> Task:
    task = await get_task_or_404(db, task_id)
    data = payload.model_dump(exclude_unset=True)

    if current_user.role == UserRole.MEMBER:
        if task.assigned_to_id != current_user.id:
            raise AppException(403, "Members can only update their own assigned tasks.")
        disallowed = set(data.keys()) - {"status"}
        if disallowed:
            raise AppException(403, "Members can only update task status.")

    project_id = data.get("project_id", task.project_id)
    assigned_to_id = data.get("assigned_to_id", task.assigned_to_id)
    await validate_project_assignment(db, project_id, assigned_to_id)

    for field, value in data.items():
        setattr(task, field, value)

    if task.due_date and task.due_date < datetime.now(UTC) and task.status != TaskStatus.COMPLETED:
        task.status = TaskStatus.OVERDUE

    await db.commit()
    return await get_task_or_404(db, task_id)


async def delete_task(db: AsyncSession, task_id: int) -> None:
    task = await db.get(Task, task_id)
    if not task:
        raise AppException(404, "Task not found.")
    await db.delete(task)
    await db.commit()


def serialize_task(task: Task) -> dict:
    return {
        "id": task.id,
        "title": task.title,
        "description": task.description,
        "priority": task.priority,
        "status": task.status,
        "due_date": task.due_date,
        "created_at": task.created_at,
        "updated_at": task.updated_at,
        "assigned_to": UserSummary.model_validate(task.assigned_to).model_dump(mode="json") if task.assigned_to else None,
        "created_by": UserSummary.model_validate(task.created_by).model_dump(mode="json"),
        "project_id": task.project_id,
        "project_name": task.project.name,
    }
