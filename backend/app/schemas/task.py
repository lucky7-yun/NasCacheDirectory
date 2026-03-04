from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class TaskBase(BaseModel):
    title: str
    description: Optional[str] = None
    assignee_id: Optional[int] = None
    status: str = "todo"
    priority: str = "normal"
    due_date: Optional[datetime] = None


class TaskCreate(TaskBase):
    project_id: int


class TaskUpdate(TaskBase):
    pass


class TaskOut(TaskBase):
    id: int
    project_id: int
    creator_id: int
    create_time: datetime
    update_time: datetime

    model_config = ConfigDict(from_attributes=True)
