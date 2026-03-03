import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.db.session import get_db
from app.db.models.user import User
from app.db.models.role import Role
from sqlalchemy.orm import Session

client = TestClient(app)

ADMIN = {"username": "admin", "password": "admin123"}
NORMAL = {"username": "user1", "password": "user123"}

def login(user):
    resp = client.post("/api/v1/auth/login", json=user)
    assert resp.status_code == 200
    return resp.json()["access_token"]

def test_user_role_rbac():
    # 管理员登录
    admin_token = login(ADMIN)
    # 普通用户注册
    resp = client.post("/api/v1/users/", json={"username": NORMAL["username"], "password": NORMAL["password"]}, headers={"Authorization": f"Bearer {admin_token}"})
    assert resp.status_code == 200
    created_user_id = resp.json().get("id") if resp.status_code == 200 else None
    # 普通用户登录
    user_token = login(NORMAL)
    # 普通用户尝试创建用户（应被拒绝）
    resp = client.post("/api/v1/users/", json={"username": "hacker", "password": "hack"}, headers={"Authorization": f"Bearer {user_token}"})
    assert resp.status_code == 403
    # 普通用户尝试创建角色（应被拒绝）
    resp = client.post("/api/v1/roles/", json={"code": "testrole", "name": "测试角色"}, headers={"Authorization": f"Bearer {user_token}"})
    assert resp.status_code == 403
    # 管理员可正常创建角色
    resp = client.post("/api/v1/roles/", json={"code": "testrole2", "name": "测试角色2"}, headers={"Authorization": f"Bearer {admin_token}"})
    assert resp.status_code == 200

    # 管理员可查看角色等级映射配置
    resp = client.get("/api/v1/roles/level-mapping", headers={"Authorization": f"Bearer {admin_token}"})
    assert resp.status_code == 200
    data = resp.json()
    assert "super" in data and "admin" in data and "user" in data
    # 普通用户尝试删除用户（应被拒绝）
    resp = client.delete(f"/api/v1/users/2", headers={"Authorization": f"Bearer {user_token}"})
    assert resp.status_code == 403
    # 管理员可删除角色
    # 管理员可删除角色
    # find role with code testrole2
    r = client.get('/api/v1/roles/', headers={"Authorization": f"Bearer {admin_token}"})
    role_id = None
    if r.status_code == 200:
        for it in r.json():
            if it.get('code') == 'testrole2':
                role_id = it.get('id')
                break
    target_role = role_id or 2
    resp = client.delete(f"/api/v1/roles/{target_role}", headers={"Authorization": f"Bearer {admin_token}"})
    assert resp.status_code == 200
    # 普通用户尝试删除角色（应被拒绝）
    resp = client.delete(f"/api/v1/roles/1", headers={"Authorization": f"Bearer {user_token}"})
    assert resp.status_code == 403

    # 管理员可删除用户（在最后删除以保持普通用户 token 有效）
    target_user = created_user_id or 2
    resp = client.delete(f"/api/v1/users/{target_user}", headers={"Authorization": f"Bearer {admin_token}"})
    assert resp.status_code == 200
