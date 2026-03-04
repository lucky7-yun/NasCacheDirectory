import os
from typing import List

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, apply_data_scope
from app.db.session import get_db
from app.db.models.knowledge import Knowledge
from app.db.models.user import User
from app.schemas.knowledge import KnowledgeCreate, KnowledgeOut, KnowledgeUpdate

router = APIRouter()


@router.get("/", response_model=List[KnowledgeOut])
def list_knowledge(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    q = db.query(Knowledge)
    q = apply_data_scope(q, Knowledge, current_user)
    return q.all()


@router.post("/", response_model=KnowledgeOut)
def create_knowledge(
    title: str,
    content: str | None = None,
    file: UploadFile | None = File(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # store file
    file_path = None
    if file:
        upload_dir = os.path.join(os.getcwd(), "uploads")
        os.makedirs(upload_dir, exist_ok=True)
        dest = os.path.join(upload_dir, file.filename)
        with open(dest, "wb") as f:
            f.write(file.file.read())
        file_path = dest

    k = Knowledge(
        title=title,
        content=content,
        file_path=file_path,
        creator_id=current_user.id,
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
