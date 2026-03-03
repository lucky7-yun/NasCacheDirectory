from datetime import datetime
from pydantic import BaseModel
from typing import Optional


class OperationLogOut(BaseModel):
    id: int
    user_id: Optional[int]
    path: str
    method: str
    status_code: int
    detail: Optional[str]
    create_time: datetime

    class Config:
        from_attributes = True
