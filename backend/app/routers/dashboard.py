from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.dependencies.auth import get_current_user
from app.models.task import Task, TaskStatus
from app.models.user import User, UserRole
from app.schemas.dashboard import DashboardSummary, RecentActivityItem, StatusCount
from app.utils.responses import success_response


router = APIRouter()


@router.get("/summary")
async def get_dashboard_summary(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    base_stmt = select(Task)
    if current_user.role == UserRole.MEMBER:
        base_stmt = base_stmt.where(Task.assigned_to_id == current_user.id)

    tasks = list((await db.scalars(base_stmt)).all())
    now = datetime.now(UTC)
    overdue_count = sum(1 for task in tasks if task.due_date and task.due_date < now and task.status != TaskStatus.COMPLETED)
    completed_count = sum(1 for task in tasks if task.status == TaskStatus.COMPLETED)
    total_count = len(tasks)
    pending_count = total_count - completed_count
    assigned_to_me = sum(1 for task in tasks if task.assigned_to_id == current_user.id)

    grouped = {}
    for task in tasks:
        grouped[task.status.value] = grouped.get(task.status.value, 0) + 1

    recent_stmt = select(Task).order_by(Task.updated_at.desc()).limit(5)
    if current_user.role == UserRole.MEMBER:
        recent_stmt = recent_stmt.where(Task.assigned_to_id == current_user.id)
    recent_tasks = list((await db.scalars(recent_stmt)).all())

    summary = DashboardSummary(
        total_tasks=total_count,
        completed_tasks=completed_count,
        pending_tasks=pending_count,
        overdue_tasks=overdue_count,
        assigned_to_me=assigned_to_me,
        tasks_by_status=[StatusCount(label=label, value=value) for label, value in grouped.items()],
        recent_activity=[
            RecentActivityItem(
                type="task",
                title=task.title,
                subtitle=f"Status changed to {task.status.value.replace('_', ' ').title()}",
                timestamp=task.updated_at.isoformat(),
            )
            for task in recent_tasks
        ],
    )
    return success_response("Dashboard summary retrieved successfully.", summary.model_dump())
