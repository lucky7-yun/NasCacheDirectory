from typing import List
import json

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.deps import get_current_user
from app.db.session import get_db
from app.db.models.role import Role
from app.db.models.user import User
from app.schemas.role import RoleCreate, RoleUpdate, RoleOut

router = APIRouter()


@router.get("/level-mapping")
def get_role_level_mapping(
    current_user: User = Depends(get_current_user),
):
    raw = (settings.RBAC_LEVEL_ROLE_CODES or "").strip()
    if not raw:
        return {"super": [], "admin": [], "user": []}
    try:
        data = json.loads(raw)
        if not isinstance(data, dict):
            raise ValueError("mapping must be object")
        return {
            "super": [str(x) for x in data.get("super", [])],
            "admin": [str(x) for x in data.get("admin", [])],
            "user": [str(x) for x in data.get("user", [])],
        }
    except Exception:
        return {"super": [], "admin": [], "user": []}


@router.get("/", response_model=List[RoleOut])
def list_roles(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    roles = db.query(Role).all()
    return roles


@router.post("/", response_model=RoleOut)
def create_role(
    data: RoleCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if not current_user.is_super:
        raise HTTPException(status_code=403, detail="Permission denied")
    existing = db.query(Role).filter(Role.code == data.code).first()
    if existing:
        return existing
    role = Role(**data.model_dump())
    db.add(role)
    db.commit()
    db.refresh(role)
    return role


@router.put("/{role_id}", response_model=RoleOut)
def update_role(
    role_id: int,
    data: RoleUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if not current_user.is_super:
        raise HTTPException(status_code=403, detail="Permission denied")
    role = db.get(Role, role_id)
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(role, field, value)
    db.commit()
    db.refresh(role)
    return role


@router.delete("/{role_id}")
def delete_role(
    role_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if not current_user.is_super:
        raise HTTPException(status_code=403, detail="Permission denied")
    role = db.get(Role, role_id)
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")
    db.delete(role)
    db.commit()
    return {"success": True}

