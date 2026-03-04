from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from sqlalchemy.orm import Session, object_session
from sqlalchemy import or_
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


def _dept_children_ids(db: Session, root_id: int) -> set[int]:
    from app.db.models.dept import Dept

    result: set[int] = set()
    if not root_id:
        return result

    queue = [root_id]
    while queue:
        current = queue.pop(0)
        if current in result:
            continue
        result.add(current)
        children = db.query(Dept.id).filter(Dept.parent_id == current).all()
        queue.extend([cid for (cid,) in children])

    return result


def _resolve_data_scope(user: User, db: Session) -> tuple[bool, set[int], bool]:
    user_ds = str(getattr(user, "data_scope", "") or "").strip().lower()
    if user_ds and user_ds != "role":
        if user_ds == "1":
            return True, set(), False
        if user_ds == "2":
            return False, {d.id for d in getattr(user, "scope_depts", [])}, False
        if user_ds == "3":
            return False, {user.dept_id} if user.dept_id else set(), False
        if user_ds == "4":
            return False, _dept_children_ids(db, user.dept_id) if user.dept_id else set(), False
        return False, set(), True

    roles = [r for r in getattr(user, "roles", []) if str(getattr(r, "status", "0")) != "1"]
    if user.is_super:
        return True, set(), False
    if not roles:
        return False, set(), True

    dept_ids: set[int] = set()
    self_only = False

    for role in roles:
        ds = str(getattr(role, "data_scope", "5") or "5")
        if ds == "1":
            return True, set(), False
        if ds == "2":
            dept_ids.update([d.id for d in getattr(role, "depts", [])])
        elif ds == "3":
            if user.dept_id:
                dept_ids.add(user.dept_id)
        elif ds == "4":
            if user.dept_id:
                dept_ids.update(_dept_children_ids(db, user.dept_id))
        else:
            self_only = True

    return False, dept_ids, self_only


def _dept_scoped_condition(model, dept_ids: set[int], db: Session):
    if not dept_ids:
        return None

    from app.db.models.user import User as U
    from app.db.models.project import Project
    from app.db.models.task import Task

    if hasattr(model, "dept_id"):
        return getattr(model, "dept_id").in_(dept_ids)

    if getattr(model, "__tablename__", "") == Task.__tablename__:
        return Task.project_id.in_(db.query(Project.id).filter(Project.dept_id.in_(dept_ids)))

    if hasattr(model, "creator_id"):
        return getattr(model, "creator_id").in_(db.query(U.id).filter(U.dept_id.in_(dept_ids)))

    if hasattr(model, "user_id"):
        return getattr(model, "user_id").in_(db.query(U.id).filter(U.dept_id.in_(dept_ids)))

    if hasattr(model, "initiator_id"):
        return getattr(model, "initiator_id").in_(db.query(U.id).filter(U.dept_id.in_(dept_ids)))

    return None


def _self_scoped_condition(model, current_user: User):
    user_id = current_user.id

    from app.db.models.task import Task

    if getattr(model, "__tablename__", "") == Task.__tablename__:
        return or_(Task.creator_id == user_id, Task.assignee_id == user_id)

    if hasattr(model, "creator_id"):
        return getattr(model, "creator_id") == user_id

    if hasattr(model, "user_id"):
        return getattr(model, "user_id") == user_id

    if hasattr(model, "initiator_id") and hasattr(model, "approver_id"):
        return or_(getattr(model, "initiator_id") == user_id, getattr(model, "approver_id") == user_id)

    return None


def apply_data_scope(query, model, current_user: User):
    db = object_session(current_user)
    if db is None:
        return query

    all_data, dept_ids, self_only = _resolve_data_scope(current_user, db)
    if all_data:
        return query

    conditions = []
    dept_cond = _dept_scoped_condition(model, dept_ids, db)
    if dept_cond is not None:
        conditions.append(dept_cond)

    if self_only or not conditions:
        self_cond = _self_scoped_condition(model, current_user)
        if self_cond is not None:
            conditions.append(self_cond)

    if not conditions:
        return query.filter(False)
    return query.filter(or_(*conditions))

