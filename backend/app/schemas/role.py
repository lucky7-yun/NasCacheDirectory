from pydantic import BaseModel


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

    class Config:
        from_attributes = True

