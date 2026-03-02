from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel


class ProjectBase(BaseModel):
    name: str
    description: Optional[str] = None
    dept_id: Optional[int] = None
    status: str = "0"


class ProjectCreate(ProjectBase):
    member_ids: List[int] = []


class ProjectUpdate(ProjectBase):
    member_ids: Optional[List[int]] = None


class ProjectOut(ProjectBase):
    id: int
    creator_id: int
    create_time: datetime
    member_ids: List[int] = []

    class Config:
        from_attributes = True
