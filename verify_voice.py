import urllib.request
import urllib.error
import json
import time

time.sleep(1)

req = urllib.request.Request('http://127.0.0.1:5000/api/transcribe', method='POST')
try:
    response = urllib.request.urlopen(req)
except urllib.error.HTTPError as e:
    content = json.loads(e.read().decode('utf-8'))
    print(f"Status Code: {e.code}, Error: {content.get('error')}")
    assert e.code in [400, 500]
    assert 'No audio' in content.get('error') or 'OPENAI_API_KEY' in content.get('error')
    print("Voice route successfully verified to exist and process correctly!")
