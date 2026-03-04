from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field


class MenuBase(BaseModel):
    name: str
    parent_id: Optional[int] = None
    path: Optional[str] = None
    component: Optional[str] = None
    type: str = "M"
    perms: Optional[str] = None
    icon: Optional[str] = None
    order_num: int = 0
    visible: str = "0"
    status: str = "0"


class MenuCreate(MenuBase):
    pass


class MenuUpdate(MenuBase):
    pass


class MenuOut(MenuBase):
    id: int
    children: List["MenuOut"] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)


MenuOut.model_rebuild()

