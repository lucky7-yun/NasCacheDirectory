from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_health():
    r = client.get("/health")
    print('health', r.status_code, r.text)

def test_login():
    r = client.post('/api/v1/auth/login', json={'username':'admin','password':'admin123'})
    print('login', r.status_code, r.text)

if __name__ == '__main__':
    test_health()
    test_login()
