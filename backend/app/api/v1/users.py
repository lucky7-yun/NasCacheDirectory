from typing import List
import hashlib
import os
import uuid

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Request
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.core.security import get_password_hash
from app.db.session import get_db
from app.db.models.user import User
from app.schemas.user import UserCreate, UserUpdate, UserOut

router = APIRouter()


@router.post("/{user_id}/avatar")
def upload_avatar(user_id: int, request: Request, file: UploadFile = File(...), db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    # allow users to upload their own avatar or super users
    if current_user.id != user_id and not current_user.is_super:
        raise HTTPException(status_code=403, detail="Forbidden")

    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # save file
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', 'static', 'avatars'))
    os.makedirs(root, exist_ok=True)
    ext = os.path.splitext(file.filename)[1] or '.png'
    fname = f"{user_id}_{uuid.uuid4().hex}{ext}"
    fpath = os.path.join(root, fname)
    with open(fpath, 'wb') as f:
        f.write(file.file.read())

    # construct public URL
    base = str(request.base_url).rstrip('/')
    avatar_url = f"{base}/static/avatars/{fname}"
    user.avatar_url = avatar_url
    db.add(user)
    db.commit()
    db.refresh(user)

    return JSONResponse({"avatar_url": avatar_url})


@router.get("/", response_model=List[UserOut])
def list_users(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    users = db.query(User).all()
    result: list[UserOut] = []
    for u in users:
        role_ids = [r.id for r in u.roles]
        # compute gravatar fallback when no avatar_url provided
        avatar = None
        if u.avatar_url:
            avatar = u.avatar_url
        elif u.email:
            m = hashlib.md5(u.email.strip().lower().encode())
            avatar = f"https://www.gravatar.com/avatar/{m.hexdigest()}?d=identicon&s=128"

        result.append(
            UserOut(
                id=u.id,
                username=u.username,
                nickname=u.nickname,
                email=u.email,
                avatar_url=avatar,
                phone=u.phone,
                dept_id=u.dept_id,
                status=u.status,
                is_super=u.is_super,
                create_time=u.create_time,
                role_ids=role_ids,
            )
        )
    return result


@router.post("/", response_model=UserOut)
def create_user(
    data: UserCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if not current_user.is_super:
        raise HTTPException(status_code=403, detail="Permission denied")
    if db.query(User).filter(User.username == data.username).first():
        raise HTTPException(status_code=400, detail="Username already exists")

    user = User(
        username=data.username,
        password_hash=get_password_hash(data.password),
        nickname=data.nickname,
        email=data.email,
        avatar_url=getattr(data, 'avatar_url', None),
        phone=data.phone,
        dept_id=data.dept_id,
        status=data.status,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    return UserOut(
        id=user.id,
        username=user.username,
        nickname=user.nickname,
        email=user.email,
        avatar_url=user.avatar_url,
        phone=user.phone,
        dept_id=user.dept_id,
        status=user.status,
        is_super=user.is_super,
        create_time=user.create_time,
        role_ids=[],
    )


@router.put("/{user_id}", response_model=UserOut)
def update_user(
    user_id: int,
    data: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if not current_user.is_super:
        raise HTTPException(status_code=403, detail="Permission denied")
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    for field, value in data.dict(exclude_unset=True).items():
        if field == "password" and value:
            user.password_hash = get_password_hash(value)
        elif field != "password":
            setattr(user, field, value)

    db.commit()
    db.refresh(user)

    return UserOut(
        id=user.id,
        username=user.username,
        nickname=user.nickname,
        email=user.email,
        avatar_url=user.avatar_url,
        phone=user.phone,
        dept_id=user.dept_id,
        status=user.status,
        is_super=user.is_super,
        create_time=user.create_time,
        role_ids=[r.id for r in user.roles],
    )


@router.delete("/{user_id}")
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if not current_user.is_super:
        raise HTTPException(status_code=403, detail="Permission denied")
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    db.delete(user)
    db.commit()
    return {"success": True}

