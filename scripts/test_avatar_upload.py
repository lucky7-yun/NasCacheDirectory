import requests

BASE='http://127.0.0.1:8080'
# get users
r = requests.get(BASE+'/api/v1/users')
# unauth GET expected 401
print('USERS (unauth)', r.status_code)

# upload for user 1 (assumes admin exists and token not required for test in this env)
# We need token: login
s = requests.Session()
lj = s.post(BASE+'/api/v1/auth/login', json={'username':'admin','password':'admin123'})
print('LOGIN', lj.status_code)
if lj.status_code!=200:
    print(lj.text)
    raise SystemExit(1)
token = lj.json()['access_token']
headers={'Authorization':f'Bearer {token}'}
files={'file':('a.png', b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR','image/png')}
uget = s.get(BASE+'/api/v1/users', headers=headers)
print('USERS (auth)', uget.status_code, uget.json()[:2])
up = s.post(BASE+'/api/v1/users/1/avatar', headers=headers, files=files)
print('UPLOAD', up.status_code, up.text)
