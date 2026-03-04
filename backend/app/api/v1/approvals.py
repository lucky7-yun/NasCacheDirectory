from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import or_, and_
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, get_user_level, is_admin_level_user
from app.db.session import get_db
from app.db.models.approval import Approval
from app.db.models.project import Project
from app.db.models.user import User
from app.db.models.approval_comment import ApprovalComment
from app.schemas.approval import ApprovalCreate, ApprovalOut, ApprovalUpdate
from app.schemas.approval_comment import ApprovalCommentCreate, ApprovalCommentOut

router = APIRouter()


def _admin_level_user_ids(db: Session) -> list[int]:
    users = db.query(User).all()
    return [u.id for u in users if is_admin_level_user(u)]


def _my_project_ids(current_user: User) -> list[int]:
    return [p.id for p in getattr(current_user, "projects", [])]


def _can_view_approval(db: Session, current_user: User, approval: Approval) -> bool:
    if current_user.is_super:
        return True
    scope_type = str(getattr(approval, "scope_type", "dept") or "dept")
    if scope_type == "project":
        if not approval.project_id:
            return False
        return approval.project_id in set(_my_project_ids(current_user))
    if not current_user.dept_id or not approval.dept_id:
        return approval.initiator_id == current_user.id or approval.approver_id == current_user.id
    return int(approval.dept_id) == int(current_user.dept_id)


@router.get("/", response_model=List[ApprovalOut])
def list_approvals(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    q = db.query(Approval)
    if current_user.is_super:
        return q.all()

    project_ids = _my_project_ids(current_user)
    conditions = []
    if current_user.dept_id:
        conditions.append(and_(Approval.scope_type == "dept", Approval.dept_id == current_user.dept_id))
    if project_ids:
        conditions.append(and_(Approval.scope_type == "project", Approval.project_id.in_(project_ids)))
    if conditions:
        q = q.filter(or_(*conditions))
    else:
        q = q.filter(or_(Approval.initiator_id == current_user.id, Approval.approver_id == current_user.id))

    return q.all()


@router.post("/", response_model=ApprovalOut)
def create_approval(data: ApprovalCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    normalized_scope = str(data.scope_type or "dept").strip().lower()
    if normalized_scope not in ("dept", "project"):
        raise HTTPException(status_code=400, detail="scope_type must be dept or project")

    dept_id = current_user.dept_id
    project_id = None
    if normalized_scope == "project":
        if not data.project_id:
            raise HTTPException(status_code=400, detail="project_id is required for project scope")
        project = db.get(Project, data.project_id)
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
        if not (current_user.is_super or any(m.id == current_user.id for m in project.members)):
            raise HTTPException(status_code=403, detail="Permission denied")
        project_id = data.project_id
        dept_id = project.dept_id

    a = Approval(
        title=data.title,
        description=data.description,
        approver_id=data.approver_id,
        scope_type=normalized_scope,
        dept_id=dept_id,
        project_id=project_id,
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
