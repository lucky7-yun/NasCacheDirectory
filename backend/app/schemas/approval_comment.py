from datetime import datetime

from pydantic import BaseModel


class ApprovalCommentCreate(BaseModel):
    content: str


class ApprovalCommentOut(BaseModel):
    id: int
    approval_id: int
    user_id: int
    content: str
    create_time: datetime

    class Config:
        from_attributes = True
