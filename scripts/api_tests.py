import requests
import sys
import os

BASE = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")

def login():
    r = requests.post(f"{BASE}/api/v1/auth/login", json={"username": "admin", "password": "admin123"})
    r.raise_for_status()
    return r.json()["access_token"]

def run():
    try:
        token = login()
        headers = {"Authorization": f"Bearer {token}"}

        # create an approval
        r = requests.post(f"{BASE}/api/v1/approvals", json={"title":"API Test","description":"e2e","approver_id":1}, headers=headers)
        r.raise_for_status()
        a = r.json()
        print('Created approval', a['id'])

        # post a comment
        r = requests.post(f"{BASE}/api/v1/approvals/{a['id']}/comments", json={"content":"hello from api_tests"}, headers=headers)
        r.raise_for_status()
        c = r.json()
        print('Posted comment', c['id'])

        # fetch comments
        r = requests.get(f"{BASE}/api/v1/approvals/{a['id']}/comments", headers=headers)
        r.raise_for_status()
        cs = r.json()
        print('Comments count', len(cs))

        # approve
        r = requests.put(f"{BASE}/api/v1/approvals/{a['id']}", json={"status":"approved"}, headers=headers)
        r.raise_for_status()
        print('Approved')

        # fetch recent logs
        r = requests.get(f"{BASE}/api/v1/logs", headers=headers)
        r.raise_for_status()
        logs = r.json()
        print('Logs count', len(logs))

        print('API tests passed')
        return 0
    except Exception as e:
        print('API tests failed:', e)
        return 2

if __name__ == '__main__':
    sys.exit(run())
