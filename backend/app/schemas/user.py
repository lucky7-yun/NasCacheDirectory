from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserBase(BaseModel):
    username: str
    nickname: Optional[str] = None
    email: Optional[EmailStr] = None
    avatar_url: Optional[str] = None
    phone: Optional[str] = None
    dept_id: Optional[int] = None
    data_scope: Optional[str] = "role"
    scope_dept_ids: Optional[List[int]] = None
    status: str = "0"


class UserCreate(UserBase):
    password: str
    role_ids: Optional[List[int]] = None


class UserUpdate(BaseModel):
    username: Optional[str] = None
    nickname: Optional[str] = None
    email: Optional[EmailStr] = None
    avatar_url: Optional[str] = None
    phone: Optional[str] = None
    dept_id: Optional[int] = None
    data_scope: Optional[str] = None
    scope_dept_ids: Optional[List[int]] = None
    status: Optional[str] = None
    password: Optional[str] = None
    role_ids: Optional[List[int]] = None


class UserOut(UserBase):
    id: int
    creator_id: Optional[int] = None
    is_super: bool
    create_time: datetime
    role_ids: List[int] = Field(default_factory=list)
    scope_dept_ids: List[int] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)

