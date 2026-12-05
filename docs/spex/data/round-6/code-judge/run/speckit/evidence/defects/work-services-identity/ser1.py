import json, sys, threading, urllib.request, urllib.error
from collections import Counter
BASE = "http://127.0.0.1:4781/api/identity"

def sign_in(email, password):
    req = urllib.request.Request(BASE + "/sign-in/password",
        data=json.dumps({"email": email, "password": password}).encode(),
        headers={"Content-Type": "application/json", "X-Requested-With": "test"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code

print("control: 10 wrong passwords one after another for office1")
print([sign_in("office1@sample.example.test", f"wrong-seq-{i}") for i in range(10)])

N = 30
out = [None] * N
gate = threading.Barrier(N)
def go(i):
    gate.wait()
    out[i] = sign_in("office2@sample.example.test", f"wrong-par-{i}")
t = [threading.Thread(target=go, args=(i,)) for i in range(N)]
[x.start() for x in t]; [x.join() for x in t]
print(f"{N} different wrong passwords at the same moment for office2 (no earlier failures)")
print(out)
print(dict(Counter(out)))
print("one more, right after:", sign_in("office2@sample.example.test", "wrong-after"))
