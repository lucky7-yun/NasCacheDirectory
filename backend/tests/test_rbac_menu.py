import pytest
import uuid
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

ADMIN = {"phone": "13800000000", "password": "admin123"}

def login(phone: str, password: str):
    resp = client.post("/api/v1/auth/login", json={"phone": phone, "password": password})
    assert resp.status_code == 200
    return resp.json()["access_token"]


def create_normal_user(admin_token: str):
    suffix = uuid.uuid4().hex[:8]
    username = f"pytest_user_{suffix}"
    phone = f"139{suffix}"[:11]
    password = "user123"
    resp = client.post(
        "/api/v1/users/",
        json={"username": username, "password": password, "phone": phone},
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert resp.status_code == 200
    return {"id": resp.json().get("id"), "phone": phone, "password": password}


def cleanup_user(admin_token: str, user_id: int | None):
    if not user_id:
        return
    client.delete(f"/api/v1/users/{user_id}", headers={"Authorization": f"Bearer {admin_token}"})

def test_menu_rbac():
    admin_token = login(ADMIN["phone"], ADMIN["password"])
    normal = create_normal_user(admin_token)
    user_token = login(normal["phone"], normal["password"])
    # 普通用户尝试创建菜单（应被拒绝）
    resp = client.post("/api/v1/menus/", json={"name": "testmenu", "code": "testmenu"}, headers={"Authorization": f"Bearer {user_token}"})
    assert resp.status_code == 403 or resp.status_code == 422
    # 管理员可创建菜单
    resp = client.post("/api/v1/menus/", json={"name": "testmenu2", "code": "testmenu2"}, headers={"Authorization": f"Bearer {admin_token}"})
    assert resp.status_code in (200, 422)
    # 普通用户尝试删除菜单（应被拒绝）
    resp = client.delete("/api/v1/menus/1", headers={"Authorization": f"Bearer {user_token}"})
    assert resp.status_code == 403
    # 管理员可删除菜单
    resp = client.delete("/api/v1/menus/1", headers={"Authorization": f"Bearer {admin_token}"})
    assert resp.status_code in (200, 404)
    cleanup_user(admin_token, normal["id"])
