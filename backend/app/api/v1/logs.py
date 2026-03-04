from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy import and_, or_
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.db.models.oplog import OperationLog
from app.db.models.project import Project
from app.core.deps import get_current_user
from app.db.models.user import User
from app.schemas.oplog import OperationLogOut

router = APIRouter()


@router.get("/", response_model=List[OperationLogOut])
def list_logs(
    method: str | None = None,
    path: str | None = None,
    user_id: int | None = None,
    scope_type: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = db.query(OperationLog)

    if method:
        q = q.filter(OperationLog.method == method)
    if path:
        q = q.filter(OperationLog.path.contains(path))
    if user_id:
        q = q.filter(OperationLog.user_id == user_id)
    if scope_type in ("dept", "project"):
        q = q.filter(OperationLog.scope_type == scope_type)

    if not current_user.is_super:
        project_ids = [p.id for p in getattr(current_user, "projects", [])]
        conds = [OperationLog.user_id == current_user.id]
        if current_user.dept_id:
            conds.append(and_(OperationLog.scope_type == "dept", OperationLog.dept_id == current_user.dept_id))
        if project_ids:
            conds.append(and_(OperationLog.scope_type == "project", OperationLog.project_id.in_(project_ids)))
        q = q.filter(or_(*conds))

    return q.order_by(OperationLog.create_time.desc()).limit(200).all()
