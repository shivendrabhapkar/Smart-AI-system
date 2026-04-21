import urllib.request

req = urllib.request.Request('http://127.0.0.1:5000/dashboard')
try:
    response = urllib.request.urlopen(req)
    url = response.geturl()
    assert '/login?next=' in url, f"URL did not redirect to login, instead went to {url}"
    print("Authentication barrier successfully blocked unauthenticated access natively routing to Login!")
except Exception as e:
    print(f"Test failed: {e}")
