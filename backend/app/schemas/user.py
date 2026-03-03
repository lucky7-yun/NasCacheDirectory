from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, EmailStr


class UserBase(BaseModel):
    username: str
    nickname: Optional[str] = None
    email: Optional[EmailStr] = None
    avatar_url: Optional[str] = None
    phone: Optional[str] = None
    dept_id: Optional[int] = None
    status: str = "0"


class UserCreate(UserBase):
    password: str
    role_ids: Optional[List[int]] = None


class UserUpdate(UserBase):
    password: Optional[str] = None
    role_ids: Optional[List[int]] = None


class UserOut(UserBase):
    id: int
    is_super: bool
    create_time: datetime
    role_ids: List[int] = []

    class Config:
        from_attributes = True

