from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field


class ProjectBase(BaseModel):
    name: str
    description: Optional[str] = None
    dept_id: Optional[int] = None
    status: str = "0"


class ProjectCreate(ProjectBase):
    member_ids: List[int] = Field(default_factory=list)


class ProjectUpdate(ProjectBase):
    member_ids: Optional[List[int]] = None


class ProjectMemberOut(BaseModel):
    id: int
    username: str
    nickname: Optional[str] = None
    email: Optional[str] = None
    avatar_url: Optional[str] = None


class ProjectOut(ProjectBase):
    id: int
    creator_id: int
    create_time: datetime
    member_ids: List[int] = Field(default_factory=list)
    member_users: List[ProjectMemberOut] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)
