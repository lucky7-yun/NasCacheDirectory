import os
import uuid
from typing import List

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Request
from sqlalchemy import or_, and_
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, apply_data_scope
from app.db.session import get_db
from app.db.models.knowledge import Knowledge
from app.db.models.project import Project
from app.db.models.user import User
from app.schemas.knowledge import KnowledgeCreate, KnowledgeOut, KnowledgeUpdate

router = APIRouter()


def _my_project_ids(current_user: User) -> list[int]:
    return [p.id for p in getattr(current_user, "projects", [])]


def _can_view_knowledge(current_user: User, item: Knowledge) -> bool:
    if current_user.is_super:
        return True
    scope_type = str(getattr(item, "scope_type", "dept") or "dept")
    if scope_type == "project":
        if not item.project_id:
            return False
        return item.project_id in set(_my_project_ids(current_user))
    if not current_user.dept_id or not item.dept_id:
        return item.creator_id == current_user.id
    return int(item.dept_id) == int(current_user.dept_id)


@router.get("/", response_model=List[KnowledgeOut])
def list_knowledge(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    q = db.query(Knowledge)
    if not current_user.is_super:
        project_ids = _my_project_ids(current_user)
        dept_filters = []
        if current_user.dept_id:
            dept_filters.append(and_(Knowledge.scope_type == "dept", Knowledge.dept_id == current_user.dept_id))
        project_filters = []
        if project_ids:
            project_filters.append(and_(Knowledge.scope_type == "project", Knowledge.project_id.in_(project_ids)))

        if dept_filters or project_filters:
            q = q.filter(or_(*(dept_filters + project_filters)))
        else:
            q = q.filter(Knowledge.creator_id == current_user.id)

    return q.all()


@router.post("/", response_model=KnowledgeOut)
def create_knowledge(
    request: Request,
    title: str = Form(...),
    content: str | None = Form(None),
    scope_type: str = Form("dept"),
    project_id: int | None = Form(None),
    file: UploadFile | None = File(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # store file
    file_path = None
    if file:
        upload_dir = os.path.join(os.getcwd(), "static", "uploads")
        os.makedirs(upload_dir, exist_ok=True)
        safe_name = os.path.basename(file.filename or "")
        ext = os.path.splitext(safe_name)[1]
        save_name = f"{uuid.uuid4().hex}{ext}"
        dest = os.path.join(upload_dir, save_name)
        with open(dest, "wb") as f:
            f.write(file.file.read())
        base = str(request.base_url).rstrip("/")
        file_path = f"{base}/static/uploads/{save_name}"

    normalized_scope = str(scope_type or "dept").strip().lower()
    if normalized_scope not in ("dept", "project"):
        raise HTTPException(status_code=400, detail="scope_type must be dept or project")

    dept_id = current_user.dept_id
    final_project_id = None
    if normalized_scope == "project":
        if not project_id:
            raise HTTPException(status_code=400, detail="project_id is required for project scope")
        project = db.get(Project, project_id)
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
        if not (current_user.is_super or any(m.id == current_user.id for m in project.members)):
            raise HTTPException(status_code=403, detail="Permission denied")
        final_project_id = project_id
        dept_id = project.dept_id

    k = Knowledge(
        title=title,
        content=content,
        file_path=file_path,
        creator_id=current_user.id,
        scope_type=normalized_scope,
        dept_id=dept_id,
        project_id=final_project_id,
    )
    db.add(k)
    db.commit()
    db.refresh(k)
    return k


@router.get("/{kid}", response_model=KnowledgeOut)
def get_knowledge(kid: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    k = db.get(Knowledge, kid)
    if not k:
        raise HTTPException(status_code=404, detail="Document not found")
    if not _can_view_knowledge(current_user, k):
        raise HTTPException(status_code=403, detail="Permission denied")
    return k


@router.put("/{kid}", response_model=KnowledgeOut)
def update_knowledge(kid: int, data: KnowledgeUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    k = db.get(Knowledge, kid)
    if not k:
        raise HTTPException(status_code=404, detail="Document not found")
    # only creator or super can update
    if not (current_user.is_super or k.creator_id == current_user.id):
        raise HTTPException(status_code=403, detail="Permission denied")

    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(k, field, value)
    db.commit()
    db.refresh(k)
    return k


@router.delete("/{kid}")
def delete_knowledge(kid: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    k = db.get(Knowledge, kid)
    if not k:
        raise HTTPException(status_code=404, detail="Document not found")
    if not (current_user.is_super or k.creator_id == current_user.id):
        raise HTTPException(status_code=403, detail="Permission denied")
    db.delete(k)
    db.commit()
    return {"success": True}
