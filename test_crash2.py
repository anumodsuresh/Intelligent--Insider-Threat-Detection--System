import requests

s = requests.Session()

login_page = s.get("http://127.0.0.1:5000/auth/login")
import re
match = re.search(r'name="csrf_token" value="(.*?)"', login_page.text)
csrf = match.group(1) if match else ""

res = s.post("http://127.0.0.1:5000/auth/login", data={
    "username": "admin",
    "password": "admin123",
    "csrf_token": csrf
})
print("Login Status:", res.status_code)
if res.status_code == 500:
    print(res.text[:1000])

