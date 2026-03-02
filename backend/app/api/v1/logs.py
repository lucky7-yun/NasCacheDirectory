from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.db.models.oplog import OperationLog
from app.core.deps import get_current_user
from app.db.models.user import User
from app.schemas.oplog import OperationLogOut

router = APIRouter()


@router.get("/", response_model=List[OperationLogOut])
def list_logs(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    # only super users can view all logs
    q = db.query(OperationLog)
    if not current_user.is_super:
        q = q.filter(OperationLog.user_id == current_user.id)
    return q.order_by(OperationLog.create_time.desc()).limit(200).all()
