from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.dependencies.auth import get_current_user, require_admin
from app.models.user import User
from app.schemas.user import UserRead
from app.utils.responses import success_response


router = APIRouter()


@router.get("")
async def list_users(
    db: Annotated[AsyncSession, Depends(get_db)],
    _: Annotated[User, Depends(require_admin)],
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    search: str | None = Query(default=None),
):
    stmt = select(User).order_by(User.full_name.asc())
    count_stmt = select(func.count(User.id))
    if search:
        predicate = or_(User.full_name.ilike(f"%{search}%"), User.email.ilike(f"%{search}%"))
        stmt = stmt.where(predicate)
        count_stmt = count_stmt.where(predicate)
    total = await db.scalar(count_stmt) or 0
    users = list((await db.scalars(stmt.offset((page - 1) * page_size).limit(page_size))).all())
    return success_response(
        "Users retrieved successfully.",
        [UserRead.model_validate(user).model_dump(mode="json") for user in users],
        {"page": page, "page_size": page_size, "total": total},
    )


@router.get("/me")
async def get_me(current_user: Annotated[User, Depends(get_current_user)]):
    return success_response("Current user retrieved successfully.", UserRead.model_validate(current_user).model_dump(mode="json"))
