import requests
import json

url = 'http://127.0.0.1:8080/api/v1/auth/login'
payload = {'username':'admin','password':'admin123'}
try:
    r = requests.post(url, json=payload, timeout=5)
    print('STATUS', r.status_code)
    try:
        print('BODY', r.json())
    except Exception:
        print('BODY_TEXT', r.text)
except Exception as e:
    print('ERR', e)
