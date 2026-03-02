import requests

BASE = "http://127.0.0.1:8080"
ADMIN = {"username": "admin", "password": "admin123"}

s = requests.Session()
try:
    r = s.post(f"{BASE}/api/v1/auth/login", json=ADMIN, timeout=5)
    r.raise_for_status()
    token = r.json().get("access_token")
    print("LOGIN OK, token (truncated):", token[:20] + "...")
except Exception as e:
    print("LOGIN ERR", e)
    raise

headers = {"Authorization": f"Bearer {token}"}

# create approval
payload = {"title": "Script Approval End-to-End", "description": "created by script", "approver_id": 1}
try:
    r = s.post(f"{BASE}/api/v1/approvals", json=payload, headers=headers, timeout=5)
    r.raise_for_status()
    created = r.json()
    print("CREATED:", created)
except Exception as e:
    print("CREATE ERR", e, getattr(e, 'response', None) and e.response.text)
    raise

# list approvals
try:
    r = s.get(f"{BASE}/api/v1/approvals", headers=headers, timeout=5)
    r.raise_for_status()
    lst = r.json()
    print("LIST COUNT:", len(lst))
except Exception as e:
    print("LIST ERR", e)
    raise

# approve the created one
try:
    aid = created.get('id')
    # ApprovalUpdate schema requires approver_id in current implementation
    # send only status (approver_id should not be required after backend change)
    r = s.put(f"{BASE}/api/v1/approvals/{aid}", json={"status": "approved"}, headers=headers, timeout=5)
    if r.status_code >= 400:
        print('APPROVE FAILED', r.status_code, r.text)
    else:
        print("APPROVED:", r.json())
except Exception as e:
    print("APPROVE ERR", e)
    raise

# fetch logs (admin is super)
try:
    r = s.get(f"{BASE}/api/v1/logs", headers=headers, timeout=5)
    r.raise_for_status()
    logs = r.json()
    print("LOGS COUNT:", len(logs))
    if logs:
        print("LATEST LOG:", logs[0])
except Exception as e:
    print("LOGS ERR", e)
    raise
