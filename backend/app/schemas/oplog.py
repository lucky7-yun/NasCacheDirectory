from datetime import datetime
from pydantic import BaseModel, ConfigDict
from typing import Optional


class OperationLogOut(BaseModel):
    id: int
    user_id: Optional[int]
    path: str
    method: str
    status_code: int
    detail: Optional[str]
    scope_type: Optional[str] = "dept"
    dept_id: Optional[int] = None
    project_id: Optional[int] = None
    create_time: datetime

    model_config = ConfigDict(from_attributes=True)
