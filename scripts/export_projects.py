import requests

LOGIN_URL = 'http://127.0.0.1:8080/api/v1/auth/login'
EXPORT_URL = 'http://127.0.0.1:8080/api/v1/export/projects'

creds = {'username': 'admin', 'password': 'admin123'}

s = requests.Session()
print('Logging in...')
r = s.post(LOGIN_URL, json=creds, timeout=10)
if r.status_code != 200:
    print('Login failed', r.status_code, r.text)
    raise SystemExit(1)

token = r.json().get('access_token')
if not token:
    print('No token received')
    raise SystemExit(1)

headers = {'Authorization': 'Bearer ' + token}
print('Requesting export...')
r = s.get(EXPORT_URL, headers=headers, stream=True, timeout=60)
if r.status_code != 200:
    print('Export failed', r.status_code, r.text)
    raise SystemExit(1)

out = 'projects_export.csv'
with open(out, 'wb') as f:
    for chunk in r.iter_content(1024*8):
        if chunk:
            f.write(chunk)
print('Saved', out)
