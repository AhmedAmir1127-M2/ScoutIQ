import time
from urllib.request import urlopen
for _ in range(60):
    try:
        with urlopen('http://127.0.0.1:8000/health', timeout=1) as response:
            if response.status == 200:
                break
    except OSError:
        time.sleep(1)
else:
    raise SystemExit('API did not become ready')
