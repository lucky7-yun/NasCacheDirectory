from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.core.security import get_password_hash
from app.db.session import get_db
from app.db.models.user import User
from app.schemas.user import UserCreate, UserUpdate, UserOut

router = APIRouter()


@router.get("/", response_model=List[UserOut])
def list_users(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    users = db.query(User).all()
    result: list[UserOut] = []
    for u in users:
        role_ids = [r.id for r in u.roles]
        result.append(
            UserOut(
                id=u.id,
                username=u.username,
                nickname=u.nickname,
                email=u.email,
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
    if db.query(User).filter(User.username == data.username).first():
        raise HTTPException(status_code=400, detail="Username already exists")

    user = User(
        username=data.username,
        password_hash=get_password_hash(data.password),
        nickname=data.nickname,
        email=data.email,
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
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    db.delete(user)
    db.commit()
    return {"success": True}

