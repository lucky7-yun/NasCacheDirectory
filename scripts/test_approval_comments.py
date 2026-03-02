import requests
import json

BASE = "http://127.0.0.1:8080"

def login():
    r = requests.post(f"{BASE}/api/v1/auth/login", json={"username": "admin", "password": "admin123"})
    r.raise_for_status()
    return r.json()["access_token"]

def create_approval(token):
    headers = {"Authorization": f"Bearer {token}"}
    data = {"title": "Comment Test", "description": "created by script", "approver_id": 1}
    r = requests.post(f"{BASE}/api/v1/approvals", json=data, headers=headers)
    r.raise_for_status()
    return r.json()

def post_comment(token, aid, content="hello comment"):
    headers = {"Authorization": f"Bearer {token}"}
    r = requests.post(f"{BASE}/api/v1/approvals/{aid}/comments", json={"content": content}, headers=headers)
    r.raise_for_status()
    return r.json()

def get_comments(token, aid):
    headers = {"Authorization": f"Bearer {token}"}
    r = requests.get(f"{BASE}/api/v1/approvals/{aid}/comments", headers=headers)
    r.raise_for_status()
    return r.json()

if __name__ == '__main__':
    t = login()
    a = create_approval(t)
    print('CREATED', a)
    c = post_comment(t, a['id'], 'first comment')
    print('COMMENTED', c)
    L = get_comments(t, a['id'])
    print('COMMENTS', L)
