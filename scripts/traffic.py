"""Generate a small amount of traffic against the local lab only."""
import time
import urllib.request
import urllib.error
for i in range(12):
    for path in ('/health', '/api/checks', '/missing-demo'):
        try:
            with urllib.request.urlopen('http://127.0.0.1:8000'+path, timeout=10) as r:
                print(i+1, path, r.status)
        except urllib.error.HTTPError as e:
            print(i+1, path, e.code)
    time.sleep(2)
