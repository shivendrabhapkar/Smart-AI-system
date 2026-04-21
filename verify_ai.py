import urllib.request
import urllib.parse
import urllib.error
import json

opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor())
urllib.request.install_opener(opener)

login_data = urllib.parse.urlencode({'username': 'testadmin1@gmail.com', 'password': 'testadmin1'}).encode('utf-8')
try:
    urllib.request.urlopen('http://127.0.0.1:5000/login', data=login_data)
except Exception:
    pass

try:
    response = urllib.request.urlopen("http://127.0.0.1:5000/api/summarize")
    data = json.loads(response.read().decode('utf-8'))
    print("Success! Summary:", data.get('summary'))
    assert 'summary' in data
except urllib.error.HTTPError as e:
    data = json.loads(e.read().decode('utf-8'))
    print(f"Graceful error handled: {e.code} - {data.get('error')}")
    assert 'OPENAI_API_KEY' in data.get('error') or 'Empty API Key' in data.get('error')
except Exception as e:
    print(f"Network error: {e}")
    raise e
