from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.schemas.auth import RefreshTokenRequest, TokenPair, UserLogin, UserRegister
from app.schemas.user import UserRead
from app.services.auth_service import authenticate_user, register_user, rotate_refresh_token
from app.utils.responses import success_response


router = APIRouter()


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(payload: UserRegister, db: Annotated[AsyncSession, Depends(get_db)]):
    user = await register_user(db, payload)
    return success_response("User registered successfully.", UserRead.model_validate(user).model_dump(mode="json"))


@router.post("/login")
async def login(payload: UserLogin, db: Annotated[AsyncSession, Depends(get_db)]):
    tokens: TokenPair = await authenticate_user(db, payload)
    return success_response("Login successful.", tokens.model_dump())


@router.post("/refresh")
async def refresh_token(payload: RefreshTokenRequest):
    tokens = rotate_refresh_token(payload.refresh_token)
    return success_response("Token refreshed successfully.", tokens.model_dump())
