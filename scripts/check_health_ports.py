import requests

ports = range(8000, 8036)
for p in ports:
    url = f"http://127.0.0.1:{p}/api/v1/health"
    try:
        r = requests.get(url, timeout=1)
        print(f"PORT:{p} {r.status_code} {r.text}")
    except Exception as e:
        print(f"PORT:{p} ERR")
