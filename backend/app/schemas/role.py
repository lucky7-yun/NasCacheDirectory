from pydantic import BaseModel, ConfigDict


class RoleBase(BaseModel):
    name: str
    code: str
    status: str = "0"


class RoleCreate(RoleBase):
    pass


class RoleUpdate(RoleBase):
    pass


class RoleOut(RoleBase):
    id: int

    model_config = ConfigDict(from_attributes=True)

