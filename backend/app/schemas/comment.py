from datetime import datetime

from pydantic import BaseModel, ConfigDict


class CommentCreate(BaseModel):
    task_id: int
    content: str


class CommentOut(BaseModel):
    id: int
    task_id: int
    user_id: int
    content: str
    create_time: datetime

    model_config = ConfigDict(from_attributes=True)
