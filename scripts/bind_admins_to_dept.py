import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BACKEND_DIR = ROOT / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.core.config import settings  # type: ignore  # noqa: E402
from app.db.session import SessionLocal  # type: ignore  # noqa: E402
from app.db.models.user import User  # type: ignore  # noqa: E402
from app.db.models.role import Role  # type: ignore  # noqa: E402
from app.db.models.dept import Dept  # type: ignore  # noqa: E402
from app.db.models.menu import Menu  # type: ignore  # noqa: E402,F401
from app.db.models.project import Project  # type: ignore  # noqa: E402,F401
from app.db.models.task import Task  # type: ignore  # noqa: E402,F401
from app.db.models.comment import Comment  # type: ignore  # noqa: E402,F401
from app.db.models.knowledge import Knowledge  # type: ignore  # noqa: E402,F401
from app.db.models.approval import Approval  # type: ignore  # noqa: E402,F401
from app.db.models.approval_comment import ApprovalComment  # type: ignore  # noqa: E402,F401
from app.db.models.oplog import OperationLog  # type: ignore  # noqa: E402,F401


def load_level_mapping() -> dict[str, list[str]]:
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


def user_level(user: User, mapping: dict[str, list[str]]) -> str:
    if user.is_super:
        return "super"

    role_codes = {
        (r.code or "").strip().lower()
        for r in getattr(user, "roles", [])
        if str(getattr(r, "status", "0")) != "1"
    }
    if role_codes.intersection(set(mapping["super"])):
        return "super"
    if role_codes.intersection(set(mapping["admin"])):
        return "admin"
    if any("admin" in code or "manager" in code for code in role_codes):
        return "admin"
    return "user"


def list_depts_and_admins(db):
    mapping = load_level_mapping()

    print("\n=== 部门列表 ===")
    depts = db.query(Dept).order_by(Dept.order_num, Dept.id).all()
    if not depts:
        print("(无部门数据)")
    for d in depts:
        status = "正常" if str(d.status) == "0" else "停用"
        print(f"- id={d.id:<3} parent={d.parent_id or 0:<3} name={d.name} status={status}")

    print("\n=== 管理员账号列表 ===")
    users = db.query(User).all()
    found = 0
    for u in users:
        level = user_level(u, mapping)
        if level not in ("super", "admin"):
            continue
        found += 1
        role_codes = [r.code for r in u.roles if str(getattr(r, "status", "0")) == "0"]
        print(
            f"- id={u.id:<3} username={u.username:<20} level={level:<5} dept_id={u.dept_id or 0:<3} "
            f"roles={','.join(role_codes) or '-'}"
        )
    if found == 0:
        print("(无管理员账号)")


def ensure_dept(db, dept_id: int | None, create_dept_name: str | None) -> int:
    if dept_id:
        dept = db.get(Dept, dept_id)
        if not dept:
            raise SystemExit(f"部门不存在: dept_id={dept_id}")
        if str(dept.status) == "1":
            raise SystemExit(f"部门已停用: dept_id={dept_id}")
        return dept_id

    if create_dept_name:
        dept = Dept(name=create_dept_name, parent_id=None, order_num=0, status="0")
        db.add(dept)
        db.commit()
        db.refresh(dept)
        print(f"已创建部门: id={dept.id}, name={dept.name}")
        return int(dept.id)

    raise SystemExit("请提供 --dept-id，或使用 --create-dept-name 自动创建部门")


def bind_admins_to_dept(db, dept_id: int, force: bool):
    mapping = load_level_mapping()
    dept = db.get(Dept, dept_id)
    if not dept:
        raise SystemExit(f"部门不存在: dept_id={dept_id}")
    if str(dept.status) == "1":
        raise SystemExit(f"部门已停用: dept_id={dept_id}")

    users = db.query(User).all()
    changed = []
    skipped = []

    for u in users:
        level = user_level(u, mapping)
        if level not in ("super", "admin"):
            continue

        if u.dept_id == dept_id:
            skipped.append((u.username, "已是目标部门"))
            continue

        if u.dept_id and not force:
            skipped.append((u.username, f"已有部门({u.dept_id})，未开启--force"))
            continue

        old_dept = u.dept_id
        u.dept_id = dept_id
        changed.append((u.username, old_dept, dept_id))

    if changed:
        db.commit()
    else:
        db.rollback()

    print("\n=== 执行结果 ===")
    print(f"目标部门: id={dept.id}, name={dept.name}")
    print(f"变更数量: {len(changed)}")
    print(f"跳过数量: {len(skipped)}")

    if changed:
        print("\n已更新:")
        for username, old_dept, new_dept in changed:
            print(f"- {username}: {old_dept or 0} -> {new_dept}")

    if skipped:
        print("\n已跳过:")
        for username, reason in skipped:
            print(f"- {username}: {reason}")


def main():
    parser = argparse.ArgumentParser(description="将管理员账号批量绑定到指定部门")
    parser.add_argument("--dept-id", type=int, help="目标部门ID")
    parser.add_argument("--create-dept-name", type=str, help="若未指定dept-id，则先创建该名称部门并绑定")
    parser.add_argument("--force", action="store_true", help="强制覆盖已有部门绑定")
    parser.add_argument("--list", action="store_true", help="仅查看部门和管理员，不做修改")
    args = parser.parse_args()

    db = SessionLocal()
    try:
        if args.list or not args.dept_id:
            list_depts_and_admins(db)
            if not args.dept_id and not args.create_dept_name:
                print("\n提示: 如需执行绑定，请追加参数: --dept-id <部门ID> [--force]")
                print("或: --create-dept-name <部门名> [--force]")
                return

        final_dept_id = ensure_dept(db, dept_id=args.dept_id, create_dept_name=args.create_dept_name)
        bind_admins_to_dept(db, dept_id=final_dept_id, force=args.force)
    finally:
        db.close()


if __name__ == "__main__":
    main()
