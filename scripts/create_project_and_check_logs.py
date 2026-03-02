import requests
import time

BASE = 'http://127.0.0.1:8080'

def login(username='admin', password='admin123'):
    r = requests.post(f'{BASE}/api/v1/auth/login', json={'username': username, 'password': password}, timeout=5)
    r.raise_for_status()
    return r.json()['access_token']

def create_project(token, name):
    headers = {'Authorization': f'Bearer {token}'}
    payload = {'name': name, 'description': 'created by script', 'member_ids': []}
    r = requests.post(f'{BASE}/api/v1/projects', json=payload, headers=headers, timeout=5)
    r.raise_for_status()
    return r.json()

def get_logs(token):
    headers = {'Authorization': f'Bearer {token}'}
    r = requests.get(f'{BASE}/api/v1/logs', headers=headers, timeout=5)
    r.raise_for_status()
    return r.json()

if __name__ == '__main__':
    try:
        tok = login()
        print('LOGIN OK, token (truncated):', tok[:40])
        name = f'Test Project {int(time.time())}'
        proj = create_project(tok, name)
        print('PROJECT CREATED:', proj)
        logs = get_logs(tok)
        print('LOGS COUNT:', len(logs))
        if logs:
            print('LATEST LOG:', logs[0])
    except Exception as e:
        print('ERR', e)
