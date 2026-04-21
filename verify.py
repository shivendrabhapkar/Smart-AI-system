import urllib.request
import urllib.parse
import time

time.sleep(1)

opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor())
urllib.request.install_opener(opener)

login_data = urllib.parse.urlencode({'username': 'testuser', 'password': 'testuser'}).encode('utf-8')
try:
    urllib.request.urlopen('http://127.0.0.1:5000/login', data=login_data)
except Exception:
    pass

data = urllib.parse.urlencode({'message': 'Test complaint message from verifier.'}).encode('utf-8')
req = urllib.request.Request('http://127.0.0.1:5000/submit', data=data)
response = urllib.request.urlopen(req)
assert response.geturl().endswith('/confirmation'), "Did not redirect to confirmation"

complaints = urllib.request.urlopen('http://127.0.0.1:5000/complaints').read().decode('utf-8')
assert 'Test complaint message from verifier.' in complaints, "Complaint not found on page"
print("Verified successfully!")
