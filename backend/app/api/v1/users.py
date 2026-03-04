from typing import List
import hashlib
import os
import uuid
import json

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Request
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from sqlalchemy import text, or_
from pydantic import BaseModel

from app.core.deps import get_current_user
from app.core.config import settings
from app.core.security import get_password_hash
from app.db.session import get_db
from app.db.models.user import User
from app.db.models.role import Role
from app.db.models.project import Project
from app.db.models.task import Task
from app.db.models.approval import Approval
from app.db.models.comment import Comment
from app.db.models.approval_comment import ApprovalComment
from app.db.models.knowledge import Knowledge
from app.db.models.oplog import OperationLog
from app.schemas.user import UserCreate, UserUpdate, UserOut

router = APIRouter()


class AvatarPresetIn(BaseModel):
    avatar_name: str


_creator_column_ready = False


def _avatars_root() -> str:
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', 'static', 'avatars'))
    os.makedirs(root, exist_ok=True)
    return root


def _avatar_public_url(request: Request, file_name: str) -> str:
    base = str(request.base_url).rstrip('/')
    return f"{base}/static/avatars/{file_name}"


def _ensure_creator_column(db: Session) -> None:
    global _creator_column_ready
    if _creator_column_ready:
        return
    ok = False
    try:
        db.execute(text("ALTER TABLE sys_user ADD COLUMN creator_id INT NULL"))
        db.commit()
        ok = True
    except Exception:
        db.rollback()
        # if column already exists or DB rejects DDL, continue and verify via a probe query
        try:
            db.execute(text("SELECT creator_id FROM sys_user LIMIT 1"))
            ok = True
        except Exception:
            ok = False
    if ok:
        _creator_column_ready = True


def _load_level_mapping() -> dict[str, list[str]]:
    raw = (settings.RBAC_LEVEL_ROLE_CODES or "").strip()
    default = {
        "super": ["super_admin", "super", "root"],
        "admin": ["admin", "manager"],
        "user": ["user", "member", "staff"],
    }
    if not raw:
        return default
    try:
        data = json.loads(raw)
        return {
            "super": [str(x).lower() for x in data.get("super", default["super"])],
            "admin": [str(x).lower() for x in data.get("admin", default["admin"])],
            "user": [str(x).lower() for x in data.get("user", default["user"])],
        }
    except Exception:
        return default


def _user_level(user: User) -> str:
    if user.is_super:
        return "super"

    mapping = _load_level_mapping()
    role_codes = {
        (r.code or "").strip().lower()
        for r in getattr(user, "roles", [])
        if str(getattr(r, "status", "0")) != "1"
    }

    if role_codes.intersection(set(mapping["super"])):
        return "super"
    if role_codes.intersection(set(mapping["admin"])):
        return "admin"
    if any("admin" in c or "manager" in c for c in role_codes):
        return "admin"
    return "user"


def _super_role_ids(db: Session) -> set[int]:
    mapping = _load_level_mapping()
    supers = set(mapping["super"])
    roles = db.query(Role).all()
    return {r.id for r in roles if (r.code or "").strip().lower() in supers}


def _to_user_out(u: User) -> UserOut:
    role_ids = [r.id for r in u.roles]
    avatar = None
    if u.avatar_url:
        avatar = u.avatar_url
    elif u.email:
        m = hashlib.md5(u.email.strip().lower().encode())
        avatar = f"https://www.gravatar.com/avatar/{m.hexdigest()}?d=identicon&s=128"

    return UserOut(
        id=u.id,
        username=u.username,
        nickname=u.nickname,
        email=u.email,
        avatar_url=avatar,
        phone=u.phone,
        dept_id=u.dept_id,
        status=u.status,
        creator_id=u.creator_id,
        is_super=u.is_super,
        create_time=u.create_time,
        role_ids=role_ids,
    )


@router.post("/{user_id}/avatar")
def upload_avatar(user_id: int, request: Request, file: UploadFile = File(...), db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    # allow users to upload their own avatar or super users
    if current_user.id != user_id and not current_user.is_super:
        raise HTTPException(status_code=403, detail="Forbidden")

    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # save file
    root = _avatars_root()
    ext = os.path.splitext(file.filename)[1] or '.png'
    fname = f"{user_id}_{uuid.uuid4().hex}{ext}"
    fpath = os.path.join(root, fname)
    with open(fpath, 'wb') as f:
        f.write(file.file.read())

    # construct public URL
    avatar_url = _avatar_public_url(request, fname)
    user.avatar_url = avatar_url
    db.add(user)
    db.commit()
    db.refresh(user)

    return JSONResponse({"avatar_url": avatar_url})


@router.get('/avatar/presets')
def list_avatar_presets(request: Request):
    root = _avatars_root()
    allowed = {'.png', '.jpg', '.jpeg', '.webp', '.gif'}
    files = []
    for name in os.listdir(root):
        ext = os.path.splitext(name)[1].lower()
        if ext in allowed and os.path.isfile(os.path.join(root, name)):
            files.append(name)
    files.sort()
    return [{"name": n, "url": _avatar_public_url(request, n)} for n in files]


@router.post('/{user_id}/avatar/preset')
def set_avatar_preset(
    user_id: int,
    data: AvatarPresetIn,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.id != user_id and not current_user.is_super:
        raise HTTPException(status_code=403, detail='Forbidden')

    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail='User not found')

    file_name = os.path.basename(data.avatar_name or '').strip()
    if not file_name:
        raise HTTPException(status_code=400, detail='avatar_name is required')

    root = _avatars_root()
    full_path = os.path.join(root, file_name)
    if not os.path.isfile(full_path):
        raise HTTPException(status_code=404, detail='Avatar preset not found')

    avatar_url = _avatar_public_url(request, file_name)
    user.avatar_url = avatar_url
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"avatar_url": avatar_url}


@router.get("/", response_model=List[UserOut])
def list_users(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    _ensure_creator_column(db)
    level = _user_level(current_user)

    query = db.query(User)
    if level == "admin":
        query = query.filter(or_(User.id == current_user.id, User.creator_id == current_user.id))
    elif level == "user":
        query = query.filter(User.id == current_user.id)

    users = query.all()
    return [_to_user_out(u) for u in users]


@router.post("/", response_model=UserOut)
def create_user(
    data: UserCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    _ensure_creator_column(db)
    level = _user_level(current_user)
    if level not in ("super", "admin"):
        raise HTTPException(status_code=403, detail="Permission denied")

    existing = db.query(User).filter(User.username == data.username).first()
    if existing:
        return _to_user_out(existing)

    if data.phone:
        phone_existing = db.query(User).filter(User.phone == data.phone).first()
        if phone_existing:
            raise HTTPException(status_code=400, detail="手机号已存在")

    role_ids = data.role_ids or []
    roles = []
    if role_ids:
        roles = db.query(Role).filter(Role.id.in_(role_ids)).all()

    if level == "admin":
        super_ids = _super_role_ids(db)
        if set(role_ids).intersection(super_ids):
            raise HTTPException(status_code=403, detail="Admin cannot assign super roles")

    user = User(
        username=data.username,
        password_hash=get_password_hash(data.password),
        nickname=data.nickname,
        email=data.email,
        avatar_url=getattr(data, 'avatar_url', None),
        phone=data.phone,
        dept_id=data.dept_id,
        status=data.status,
        creator_id=current_user.id,
    )
    user.roles = roles
    db.add(user)
    db.commit()
    db.refresh(user)

    return _to_user_out(user)


@router.put("/{user_id}", response_model=UserOut)
def update_user(
    user_id: int,
    data: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    _ensure_creator_column(db)
    level = _user_level(current_user)

    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if level == "user" and user.id != current_user.id:
        raise HTTPException(status_code=403, detail="Permission denied")
    if level == "admin":
        if user.is_super:
            raise HTTPException(status_code=403, detail="Permission denied")
        if user.id != current_user.id and user.creator_id != current_user.id:
            raise HTTPException(status_code=403, detail="Permission denied")
    if level not in ("super", "admin", "user"):
        raise HTTPException(status_code=403, detail="Permission denied")

    payload = data.model_dump(exclude_unset=True)
    role_ids = payload.pop("role_ids", None)

    new_phone = payload.get("phone")
    if new_phone:
        phone_existing = db.query(User).filter(User.phone == new_phone, User.id != user_id).first()
        if phone_existing:
            raise HTTPException(status_code=400, detail="手机号已存在")

    if level == "user" and role_ids is not None:
        raise HTTPException(status_code=403, detail="Permission denied")
    if level == "user" and "status" in payload:
        raise HTTPException(status_code=403, detail="Permission denied")

    if level == "admin" and role_ids is not None:
        super_ids = _super_role_ids(db)
        if set(role_ids).intersection(super_ids):
            raise HTTPException(status_code=403, detail="Admin cannot assign super roles")

    for field, value in payload.items():
        if field == "password" and value:
            user.password_hash = get_password_hash(value)
        elif field != "password":
            setattr(user, field, value)

    if role_ids is not None:
        roles = db.query(Role).filter(Role.id.in_(role_ids)).all() if role_ids else []
        user.roles = roles

    db.commit()
    db.refresh(user)

    return _to_user_out(user)


@router.delete("/{user_id}")
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    _ensure_creator_column(db)
    level = _user_level(current_user)
    if level not in ("super", "admin"):
        raise HTTPException(status_code=403, detail="Permission denied")

    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if user.id == current_user.id:
        raise HTTPException(status_code=400, detail="Cannot delete current user")

    if level == "admin":
        if user.is_super:
            raise HTTPException(status_code=403, detail="Permission denied")
        if user.creator_id != current_user.id:
            raise HTTPException(status_code=403, detail="Permission denied")

    # Reassign and detach related resources to avoid FK failures
    try:
        admin_user = db.query(User).filter(User.is_super == True).first()
        if admin_user and admin_user.id != user_id:
            db.query(Project).filter(Project.creator_id == user_id).update(
                {"creator_id": admin_user.id}, synchronize_session=False
            )
            db.query(Task).filter(Task.creator_id == user_id).update(
                {"creator_id": admin_user.id}, synchronize_session=False
            )
            db.query(Task).filter(Task.assignee_id == user_id).update(
                {"assignee_id": None}, synchronize_session=False
            )
            db.query(Knowledge).filter(Knowledge.creator_id == user_id).update(
                {"creator_id": admin_user.id}, synchronize_session=False
            )
            db.query(Approval).filter(Approval.initiator_id == user_id).update(
                {"initiator_id": admin_user.id}, synchronize_session=False
            )
            db.query(Approval).filter(Approval.approver_id == user_id).update(
                {"approver_id": admin_user.id}, synchronize_session=False
            )
            db.query(Comment).filter(Comment.user_id == user_id).update(
                {"user_id": admin_user.id}, synchronize_session=False
            )
            db.query(ApprovalComment).filter(ApprovalComment.user_id == user_id).update(
                {"user_id": admin_user.id}, synchronize_session=False
            )
            db.query(OperationLog).filter(OperationLog.user_id == user_id).update(
                {"user_id": admin_user.id}, synchronize_session=False
            )
            db.query(User).filter(User.creator_id == user_id).update(
                {"creator_id": admin_user.id}, synchronize_session=False
            )

            # clear M2M references
            user.roles = []
            user.projects = []
        else:
            # if no other admin, prevent deletion to avoid orphaned FK
            raise HTTPException(status_code=400, detail="Cannot delete the only admin or user with owned resources")
        db.flush()
    except HTTPException:
        raise
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Delete user failed due to related resources")

    db.delete(user)
    db.commit()
    return {"success": True}

