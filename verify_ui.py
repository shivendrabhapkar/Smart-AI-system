import urllib.request
import urllib.parse
import time

time.sleep(1)

opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor())
urllib.request.install_opener(opener)

login_data = urllib.parse.urlencode({'username': 'testadmin1@gmail.com', 'password': 'testadmin1'}).encode('utf-8')
try:
    urllib.request.urlopen('http://127.0.0.1:5000/login', data=login_data)
except Exception:
    pass

try:
    response = urllib.request.urlopen('http://127.0.0.1:5000/dashboard')
    content = response.read().decode('utf-8')
    assert 'Category Distribution' in content
    assert 'categoryChart' in content
    assert response.getcode() == 200
    print("UI Dashboard Verified OK!")
except Exception as e:
    print(f"Error: {e}")
