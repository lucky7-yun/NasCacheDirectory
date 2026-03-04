import argparse
import json
from pathlib import Path
from typing import Any

import requests


BASE = "http://127.0.0.1:8000"


def login(username: str, password: str) -> tuple[bool, int]:
    try:
        r = requests.post(
            f"{BASE}/api/v1/auth/login",
            json={"username": username, "password": password},
            timeout=8,
        )
        return r.status_code == 200, r.status_code
    except Exception:
        return False, 0


def get_users(admin_username: str, admin_password: str) -> list[dict]:
    r = requests.post(
        f"{BASE}/api/v1/auth/login",
        json={"username": admin_username, "password": admin_password},
        timeout=8,
    )
    r.raise_for_status()
    token = r.json()["access_token"]
    users = requests.get(
        f"{BASE}/api/v1/users",
        headers={"Authorization": f"Bearer {token}"},
        timeout=8,
    )
    users.raise_for_status()
    return users.json()


def guess_password(username: str) -> str | None:
    if username == "admin":
        return "admin123"
    if username == "user1":
        return "user123"
    if username.startswith("admin_scope_"):
        return "Admin123!"
    if username.startswith("user_child_"):
        return "User123!"
    return None


def load_password_map(file_path: str | None) -> dict[str, str]:
    if not file_path:
        return {}
    p = Path(file_path)
    if not p.exists():
        return {}
    try:
        data: Any = json.loads(p.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            return {str(k): str(v) for k, v in data.items()}
    except Exception:
        return {}
    return {}


def resolve_password(username: str, password_map: dict[str, str]) -> str | None:
    if username in password_map:
        return password_map[username]
    return guess_password(username)


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify user-management users and login status")
    parser.add_argument("--admin-username", default="admin")
    parser.add_argument("--admin-password", default="admin123")
    parser.add_argument(
        "--credentials-file",
        default="scripts/user_login_credentials.json",
        help="JSON mapping: {\"username\": \"password\"} for users with custom passwords",
    )
    parser.add_argument(
        "--mark-success",
        action="store_true",
        default=True,
        help="Mark successful login users explicitly",
    )
    args = parser.parse_args()

    password_map = load_password_map(args.credentials_file)
    users = get_users(args.admin_username, args.admin_password)
    users.sort(key=lambda x: x.get("id") or 0)

    print(f"total_users={len(users)}")
    print(f"credentials_file={args.credentials_file}")

    for u in users:
        username = str(u.get("username", ""))
        creator_id = u.get("creator_id")
        status = str(u.get("status", "0"))
        password = resolve_password(username, password_map)
        if password:
            ok, http_status = login(username, password)
            if ok:
                tag = "[可正常登录]" if args.mark_success else ""
                print(
                    f"id={u.get('id')} username={username}{tag} creator_id={creator_id} user_status={status} login_ok=True http={http_status}"
                )
            else:
                print(
                    f"id={u.get('id')} username={username}[应无法正常登录] creator_id={creator_id} user_status={status} login_ok=False http={http_status}"
                )
        else:
            print(
                f"id={u.get('id')} username={username}[未验证-缺少密码映射] creator_id={creator_id} user_status={status} login_ok=unknown"
            )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
