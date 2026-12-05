import time, urllib.request, urllib.error
_open = urllib.request.OpenerDirector.open
def _retry(self, *a, **k):
    for _ in range(40):
        try:
            return _open(self, *a, **k)
        except urllib.error.HTTPError as e:
            if e.code != 503:
                raise
            time.sleep(3)
    return _open(self, *a, **k)
urllib.request.OpenerDirector.open = _retry
