import pytest
import uuid
from fastapi.testclient import TestClient
from app.main import app
from app.db.session import get_db
from app.db.models.user import User
from app.db.models.role import Role
from sqlalchemy.orm import Session

client = TestClient(app)

ADMIN = {"phone": "13800000000", "password": "admin123"}

def login(phone: str, password: str):
    resp = client.post("/api/v1/auth/login", json={"phone": phone, "password": password})
    assert resp.status_code == 200
    return resp.json()["access_token"]

def test_user_role_rbac():
    # 管理员登录
    admin_token = login(ADMIN["phone"], ADMIN["password"])
    suffix = uuid.uuid4().hex[:8]
    normal_username = f"pytest_user_{suffix}"
    normal_phone = f"139{suffix}"[:11]
    normal_password = "user123"
    role_code = f"testrole_{suffix}"
    # 普通用户注册
    resp = client.post("/api/v1/users/", json={"username": normal_username, "password": normal_password, "phone": normal_phone}, headers={"Authorization": f"Bearer {admin_token}"})
    assert resp.status_code == 200
    created_user_id = resp.json().get("id") if resp.status_code == 200 else None
    # 普通用户登录
    user_token = login(normal_phone, normal_password)
    # 普通用户尝试创建用户（应被拒绝）
    resp = client.post("/api/v1/users/", json={"username": "hacker", "password": "hack"}, headers={"Authorization": f"Bearer {user_token}"})
    assert resp.status_code == 403
    # 普通用户尝试创建角色（应被拒绝）
    resp = client.post("/api/v1/roles/", json={"code": "testrole", "name": "测试角色"}, headers={"Authorization": f"Bearer {user_token}"})
    assert resp.status_code == 403
    # 管理员可正常创建角色
    resp = client.post("/api/v1/roles/", json={"code": role_code, "name": "测试角色2"}, headers={"Authorization": f"Bearer {admin_token}"})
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
            if it.get('code') == role_code:
                role_id = it.get('id')
                break
    assert role_id is not None
    target_role = role_id
    resp = client.delete(f"/api/v1/roles/{target_role}", headers={"Authorization": f"Bearer {admin_token}"})
    assert resp.status_code == 200
    # 普通用户尝试删除角色（应被拒绝）
    resp = client.delete(f"/api/v1/roles/1", headers={"Authorization": f"Bearer {user_token}"})
    assert resp.status_code == 403

    # 管理员可删除用户（在最后删除以保持普通用户 token 有效）
    target_user = created_user_id or 2
    resp = client.delete(f"/api/v1/users/{target_user}", headers={"Authorization": f"Bearer {admin_token}"})
    assert resp.status_code == 200
