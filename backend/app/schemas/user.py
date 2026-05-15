from datetime import datetime

from pydantic import EmailStr

from app.models.user import UserRole
from app.schemas.common import ORMModel


class UserRead(ORMModel):
    id: int
    full_name: str
    email: EmailStr
    role: UserRole
    is_active: bool
    created_at: datetime


class UserSummary(ORMModel):
    id: int
    full_name: str
    email: EmailStr
    role: UserRole
