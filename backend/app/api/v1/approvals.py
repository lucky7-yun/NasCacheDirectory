from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, get_user_level, is_admin_level_user
from app.db.session import get_db
from app.db.models.approval import Approval
from app.db.models.user import User
from app.db.models.approval_comment import ApprovalComment
from app.schemas.approval import ApprovalCreate, ApprovalOut, ApprovalUpdate
from app.schemas.approval_comment import ApprovalCommentCreate, ApprovalCommentOut

router = APIRouter()


def _admin_level_user_ids(db: Session) -> list[int]:
    users = db.query(User).all()
    return [u.id for u in users if is_admin_level_user(u)]


def _can_view_approval(db: Session, current_user: User, approval: Approval) -> bool:
    if current_user.is_super:
        return True

    level = get_user_level(current_user)
    if level == "admin":
        if approval.initiator_id == current_user.id:
            return True
        admin_ids = _admin_level_user_ids(db)
        return bool(approval.approver_id and approval.approver_id in admin_ids)

    return bool(
        approval.initiator_id == current_user.id
        or (approval.approver_id and approval.approver_id == current_user.id)
    )


@router.get("/", response_model=List[ApprovalOut])
def list_approvals(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    q = db.query(Approval)
    if current_user.is_super:
        return q.all()

    level = get_user_level(current_user)
    if level == "admin":
        admin_ids = _admin_level_user_ids(db)
        q = q.filter(
            or_(
                Approval.initiator_id == current_user.id,
                Approval.approver_id == current_user.id,
                Approval.approver_id.in_(admin_ids),
            )
        )
        return q.all()

    q = q.filter(
        or_(
            Approval.initiator_id == current_user.id,
            Approval.approver_id == current_user.id,
        )
    )
    return q.all()


@router.post("/", response_model=ApprovalOut)
def create_approval(data: ApprovalCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    a = Approval(
        title=data.title,
        description=data.description,
        approver_id=data.approver_id,
        target_type=data.target_type,
        target_id=data.target_id,
        initiator_id=current_user.id,
    )
    db.add(a)
    db.commit()
    db.refresh(a)
    return a


@router.get("/{aid}", response_model=ApprovalOut)
def get_approval(aid: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    a = db.get(Approval, aid)
    if not a:
        raise HTTPException(status_code=404, detail="Approval not found")
    if not _can_view_approval(db, current_user, a):
        raise HTTPException(status_code=403, detail="Permission denied")
    return a


@router.get("/{aid}/comments", response_model=List[ApprovalCommentOut])
def list_comments(aid: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    a = db.get(Approval, aid)
    if not a:
        raise HTTPException(status_code=404, detail="Approval not found")
    if not _can_view_approval(db, current_user, a):
        raise HTTPException(status_code=403, detail="Permission denied")
    return db.query(ApprovalComment).filter(ApprovalComment.approval_id == aid).all()


@router.post("/{aid}/comments", response_model=ApprovalCommentOut)
def create_comment(aid: int, data: ApprovalCommentCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    a = db.get(Approval, aid)
    if not a:
        raise HTTPException(status_code=404, detail="Approval not found")
    if not _can_view_approval(db, current_user, a):
        raise HTTPException(status_code=403, detail="Permission denied")
    c = ApprovalComment(approval_id=aid, user_id=current_user.id, content=data.content)
    db.add(c)
    db.commit()
    db.refresh(c)
    return c


@router.put("/{aid}", response_model=ApprovalOut)
def update_approval(aid: int, data: ApprovalUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    a = db.get(Approval, aid)
    if not a:
        raise HTTPException(status_code=404, detail="Approval not found")
    # only approver or super can change status
    if data.status and data.status in ("approved", "rejected"):
        if not (current_user.is_super or (a.approver_id and a.approver_id == current_user.id)):
            raise HTTPException(status_code=403, detail="Permission denied")
        a.status = data.status
    db.commit()
    db.refresh(a)
    return a


@router.delete("/{aid}")
def delete_approval(aid: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    a = db.get(Approval, aid)
    if not a:
        raise HTTPException(status_code=404, detail="Approval not found")
    if not (current_user.is_super or a.initiator_id == current_user.id):
        raise HTTPException(status_code=403, detail="Permission denied")
    db.delete(a)
    db.commit()
    return {"success": True}
