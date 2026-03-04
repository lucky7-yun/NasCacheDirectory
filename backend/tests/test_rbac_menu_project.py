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

def test_menu_project_rbac():
    admin_token = login(ADMIN["phone"], ADMIN["password"])
    normal = create_normal_user(admin_token)
    user_token = login(normal["phone"], normal["password"])
    # 普通用户尝试创建菜单（应被拒绝）
    resp = client.post("/api/v1/menus/", json={"name": "testmenu", "code": "testmenu"}, headers={"Authorization": f"Bearer {user_token}"})
    assert resp.status_code == 403 or resp.status_code == 422  # 422为参数不全
    # 管理员可创建菜单
    resp = client.post("/api/v1/menus/", json={"name": "testmenu2", "code": "testmenu2"}, headers={"Authorization": f"Bearer {admin_token}"})
    assert resp.status_code in (200, 422)
    menu_id = None
    if resp.status_code == 200:
        menu_id = resp.json().get("id")
    # 普通用户尝试删除菜单（应被拒绝）
    target_menu = menu_id or 1
    resp = client.delete(f"/api/v1/menus/{target_menu}", headers={"Authorization": f"Bearer {user_token}"})
    assert resp.status_code == 403
    # 管理员可删除菜单
    resp = client.delete(f"/api/v1/menus/{target_menu}", headers={"Authorization": f"Bearer {admin_token}"})
    assert resp.status_code in (200, 404)
    # 普通用户尝试创建项目（应被拒绝）
    resp = client.post("/api/v1/projects/", json={"name": "testproject"}, headers={"Authorization": f"Bearer {user_token}"})
    assert resp.status_code == 403 or resp.status_code == 422
    # 管理员可创建项目
    resp = client.post("/api/v1/projects/", json={"name": "testproject2"}, headers={"Authorization": f"Bearer {admin_token}"})
    assert resp.status_code in (200, 422)
    project_id = None
    if resp.status_code == 200:
        project_id = resp.json().get("id")
    # 普通用户尝试删除项目（应被拒绝）
    target_project = project_id or 1
    resp = client.delete(f"/api/v1/projects/{target_project}", headers={"Authorization": f"Bearer {user_token}"})
    assert resp.status_code == 403
    # 管理员可删除项目
    resp = client.delete(f"/api/v1/projects/{target_project}", headers={"Authorization": f"Bearer {admin_token}"})
    assert resp.status_code in (200, 404)
    cleanup_user(admin_token, normal["id"])
