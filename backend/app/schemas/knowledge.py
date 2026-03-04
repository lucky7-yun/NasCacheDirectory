from datetime import datetime
from pydantic import BaseModel, ConfigDict
from typing import Optional


class KnowledgeBase(BaseModel):
    title: str
    content: Optional[str] = None


class KnowledgeCreate(KnowledgeBase):
    pass


class KnowledgeUpdate(KnowledgeBase):
    version: Optional[int]


class KnowledgeOut(KnowledgeBase):
    id: int
    file_path: Optional[str]
    version: int
    creator_id: int
    scope_type: Optional[str] = "dept"
    dept_id: Optional[int] = None
    project_id: Optional[int] = None
    status: str
    create_time: datetime
    update_time: datetime

    model_config = ConfigDict(from_attributes=True)
