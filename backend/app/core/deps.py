from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from sqlalchemy.orm import Session
import json

from app.core.config import settings
from app.db.session import get_db
from app.db.models.user import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


def get_current_user(
    db: Session = Depends(get_db),
    token: str = Depends(oauth2_scheme),
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
    )
    try:
        payload = jwt.decode(
            token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM]
        )
        user_id: str | None = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    user = db.get(User, int(user_id))
    if user is None or user.status != "0":
        raise credentials_exception
    return user


def has_permission(user: User, perm: str) -> bool:
    if user.is_super:
        return True
    # roles -> menus -> perms
    for role in getattr(user, "roles", []):
        for m in getattr(role, "menus", []):
            if not m.perms:
                continue
            # perms may be comma separated
            perms = [p.strip() for p in m.perms.split(',') if p.strip()]
            if perm in perms:
                return True
    return False


def require_permission(perm: str):
    def _dep(current_user: User = Depends(get_current_user)):
        if not has_permission(current_user, perm):
            raise HTTPException(status_code=403, detail="Permission denied")
        return True

    return _dep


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


def get_user_level(user: User) -> str:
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


def is_admin_level_user(user: User) -> bool:
    return get_user_level(user) in ("super", "admin")


def apply_data_scope(query, model, current_user: User):
    """Apply simple data scope filtering to a SQLAlchemy query.

    Rules:
    - super users: no filter
    - if any role.data_scope == '1' -> no filter (all data)
    - otherwise for Project: only projects where user is member
    - for Task: tasks where user is creator or assignee or member of project
    - fallback: filter by creator_id == current_user.id when attribute exists
    """
    if current_user.is_super:
        return query

    for r in getattr(current_user, "roles", []):
        if getattr(r, "data_scope", None) == "1":
            return query

    # project-specific
    try:
        from app.db.models.project import Project
        from app.db.models.task import Task
    except Exception:
        Project = None
        Task = None

    if Project and getattr(model, "__tablename__", "") == Project.__tablename__:
        # require membership
        from app.db.models.user import User as _User
        return query.join(Project.members).filter(_User.id == current_user.id)

    if Task and getattr(model, "__tablename__", "") == Task.__tablename__:
        from app.db.models.project import Project as P
        from app.db.models.user import User as _User
        return query.join(P).join(P.members).filter(
            (Task.creator_id == current_user.id) | (Task.assignee_id == current_user.id) | (_User.id == current_user.id)
        )

    # generic fallback
    if hasattr(model, "creator_id"):
        return query.filter(getattr(model, "creator_id") == current_user.id)

    return query

