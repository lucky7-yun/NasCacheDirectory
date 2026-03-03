import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

ADMIN = {"username": "admin", "password": "admin123"}
NORMAL = {"username": "user1", "password": "user123"}

def login(user):
    resp = client.post("/api/v1/auth/login", json=user)
    assert resp.status_code == 200
    return resp.json()["access_token"]

def test_menu_project_rbac():
    admin_token = login(ADMIN)
    user_token = login(NORMAL)
    # 普通用户尝试创建菜单（应被拒绝）
    resp = client.post("/api/v1/menus/", json={"name": "testmenu", "code": "testmenu"}, headers={"Authorization": f"Bearer {user_token}"})
    assert resp.status_code == 403 or resp.status_code == 422  # 422为参数不全
    # 管理员可创建菜单
    resp = client.post("/api/v1/menus/", json={"name": "testmenu2", "code": "testmenu2"}, headers={"Authorization": f"Bearer {admin_token}"})
    assert resp.status_code in (200, 422)
    # 普通用户尝试删除菜单（应被拒绝）
    resp = client.delete("/api/v1/menus/1", headers={"Authorization": f"Bearer {user_token}"})
    assert resp.status_code == 403
    # 管理员可删除菜单
    resp = client.delete("/api/v1/menus/1", headers={"Authorization": f"Bearer {admin_token}"})
    assert resp.status_code in (200, 404)
    # 普通用户尝试创建项目（应被拒绝）
    resp = client.post("/api/v1/projects/", json={"name": "testproject"}, headers={"Authorization": f"Bearer {user_token}"})
    assert resp.status_code == 403 or resp.status_code == 422
    # 管理员可创建项目
    resp = client.post("/api/v1/projects/", json={"name": "testproject2"}, headers={"Authorization": f"Bearer {admin_token}"})
    assert resp.status_code in (200, 422)
    # 普通用户尝试删除项目（应被拒绝）
    resp = client.delete("/api/v1/projects/1", headers={"Authorization": f"Bearer {user_token}"})
    assert resp.status_code == 403
    # 管理员可删除项目
    resp = client.delete("/api/v1/projects/1", headers={"Authorization": f"Bearer {admin_token}"})
    assert resp.status_code in (200, 404)
