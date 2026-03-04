from typing import List

from fastapi import APIRouter, Depends
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.db.session import get_db
from app.db.models.dept import Dept
from app.db.models.user import User

router = APIRouter()


class DeptOut(BaseModel):
    id: int
    parent_id: int | None = None
    name: str
    status: str

    model_config = ConfigDict(from_attributes=True)


@router.get("/", response_model=List[DeptOut])
def list_depts(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return db.query(Dept).order_by(Dept.order_num, Dept.id).all()
