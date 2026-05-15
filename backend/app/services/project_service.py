from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload, selectinload

from app.core.exceptions import AppException
from app.models.project import Project
from app.models.project_member import ProjectMember
from app.models.task import Task
from app.models.user import User, UserRole
from app.schemas.project import ProjectCreate, ProjectUpdate
from app.schemas.user import UserSummary


async def _ensure_members_exist(db: AsyncSession, member_ids: list[int]) -> list[User]:
    if not member_ids:
        return []
    members = list((await db.scalars(select(User).where(User.id.in_(member_ids)))).all())
    if len(members) != len(set(member_ids)):
        raise AppException(404, "One or more selected members do not exist.")
    return members


async def get_project_or_404(db: AsyncSession, project_id: int) -> Project:
    project = await db.scalar(
        select(Project)
        .where(Project.id == project_id)
        .options(
            joinedload(Project.created_by),
            selectinload(Project.members).joinedload(ProjectMember.user),
            selectinload(Project.tasks),
        )
    )
    if not project:
        raise AppException(404, "Project not found.")
    return project


async def list_projects(
    db: AsyncSession, current_user: User, page: int, page_size: int, search: str | None, status: str | None
) -> tuple[list[Project], int]:
    stmt = (
        select(Project)
        .options(joinedload(Project.created_by), selectinload(Project.members).joinedload(ProjectMember.user), selectinload(Project.tasks))
        .order_by(Project.updated_at.desc())
    )
    count_stmt = select(func.count(Project.id))

    if current_user.role == UserRole.MEMBER:
        stmt = stmt.join(ProjectMember).where(ProjectMember.user_id == current_user.id)
        count_stmt = count_stmt.join(ProjectMember).where(ProjectMember.user_id == current_user.id)

    if search:
        predicate = or_(Project.name.ilike(f"%{search}%"), Project.description.ilike(f"%{search}%"))
        stmt = stmt.where(predicate)
        count_stmt = count_stmt.where(predicate)
    if status:
        stmt = stmt.where(Project.status == status)
        count_stmt = count_stmt.where(Project.status == status)

    total = await db.scalar(count_stmt) or 0
    projects = list((await db.scalars(stmt.offset((page - 1) * page_size).limit(page_size))).unique().all())
    return projects, total


async def create_project(db: AsyncSession, current_user: User, payload: ProjectCreate) -> Project:
    await _ensure_members_exist(db, payload.member_ids)
    project = Project(
        name=payload.name,
        description=payload.description,
        status=payload.status,
        created_by_id=current_user.id,
    )
    db.add(project)
    await db.flush()

    memberships = {current_user.id, *payload.member_ids}
    db.add_all([ProjectMember(project_id=project.id, user_id=user_id) for user_id in memberships])

    await db.commit()
    return await get_project_or_404(db, project.id)


async def update_project(db: AsyncSession, project_id: int, payload: ProjectUpdate) -> Project:
    project = await get_project_or_404(db, project_id)
    data = payload.model_dump(exclude_unset=True)
    member_ids = data.pop("member_ids", None)

    for field, value in data.items():
        setattr(project, field, value)

    if member_ids is not None:
        await _ensure_members_exist(db, member_ids)
        existing = {member.user_id: member for member in project.members}
        desired = set(member_ids)
        desired.add(project.created_by_id)
        for user_id, membership in existing.items():
            if user_id not in desired:
                await db.delete(membership)
        for user_id in desired:
            if user_id not in existing:
                db.add(ProjectMember(project_id=project.id, user_id=user_id))

    await db.commit()
    return await get_project_or_404(db, project_id)


async def delete_project(db: AsyncSession, project_id: int) -> None:
    project = await db.get(Project, project_id)
    if not project:
        raise AppException(404, "Project not found.")
    await db.delete(project)
    await db.commit()


async def validate_project_assignment(db: AsyncSession, project_id: int, assigned_to_id: int | None) -> None:
    if assigned_to_id is None:
        return
    membership = await db.scalar(
        select(ProjectMember).where(ProjectMember.project_id == project_id, ProjectMember.user_id == assigned_to_id)
    )
    if not membership:
        raise AppException(400, "Assigned user must belong to the selected project.")


def serialize_project(project: Project) -> dict:
    return {
        "id": project.id,
        "name": project.name,
        "description": project.description,
        "status": project.status,
        "created_at": project.created_at,
        "updated_at": project.updated_at,
        "created_by": UserSummary.model_validate(project.created_by).model_dump(mode="json"),
        "members": [UserSummary.model_validate(member.user).model_dump(mode="json") for member in project.members],
        "task_count": len(project.tasks),
    }
