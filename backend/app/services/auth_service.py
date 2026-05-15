from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppException
from app.core.security import create_access_token, create_refresh_token, get_password_hash, verify_password
from app.models.user import User, UserRole
from app.schemas.auth import TokenPair, UserLogin, UserRegister


async def register_user(db: AsyncSession, payload: UserRegister, role: UserRole = UserRole.MEMBER) -> User:
    existing_user = await db.scalar(select(User).where(User.email == payload.email.lower()))
    if existing_user:
        raise AppException(409, "A user with this email already exists.")

    user = User(
        full_name=payload.full_name,
        email=payload.email.lower(),
        password_hash=get_password_hash(payload.password),
        role=role,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


async def authenticate_user(db: AsyncSession, payload: UserLogin) -> TokenPair:
    user = await db.scalar(select(User).where(User.email == payload.email.lower(), User.is_active.is_(True)))
    if not user or not verify_password(payload.password, user.password_hash):
        raise AppException(401, "Invalid email or password.")

    return TokenPair(
        access_token=create_access_token(str(user.id)),
        refresh_token=create_refresh_token(str(user.id)),
    )


def rotate_refresh_token(refresh_token: str) -> TokenPair:
    from app.core.security import decode_token

    try:
        payload = decode_token(refresh_token)
        if payload.get("type") != "refresh":
            raise AppException(401, "Invalid refresh token.")
        subject = payload["sub"]
    except (ValueError, KeyError, TypeError) as exc:
        raise AppException(401, "Invalid refresh token.") from exc

    return TokenPair(
        access_token=create_access_token(str(subject)),
        refresh_token=create_refresh_token(str(subject)),
    )
