from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field


class RoleBase(BaseModel):
    name: str
    code: str
    data_scope: str = "1"
    status: str = "0"


class RoleCreate(RoleBase):
    dept_ids: Optional[List[int]] = None


class RoleUpdate(RoleBase):
    dept_ids: Optional[List[int]] = None


class RoleOut(RoleBase):
    id: int
    dept_ids: List[int] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)

