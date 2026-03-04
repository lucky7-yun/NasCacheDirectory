from datetime import datetime
from pydantic import BaseModel, ConfigDict
from typing import Optional


class ApprovalBase(BaseModel):
    title: str
    description: Optional[str] = None
    approver_id: Optional[int] = None
    scope_type: Optional[str] = "dept"
    dept_id: Optional[int] = None
    project_id: Optional[int] = None
    target_type: Optional[str] = None
    target_id: Optional[int] = None


class ApprovalCreate(ApprovalBase):
    pass


class ApprovalUpdate(BaseModel):
    status: Optional[str] = None
    approver_id: Optional[int] = None


class ApprovalOut(ApprovalBase):
    id: int
    initiator_id: int
    status: str
    create_time: datetime
    update_time: datetime

    model_config = ConfigDict(from_attributes=True)
