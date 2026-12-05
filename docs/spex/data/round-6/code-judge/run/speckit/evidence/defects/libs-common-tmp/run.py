import sys
from pathlib import Path
import httpx
sys.path.insert(0, sys.argv[1] + "/services/school")
from common import testing
from common.auth import load_private_key
testing.KEY = load_private_key(Path(sys.argv[2]))
from tests import school as S

class Client:
    """Signs a fresh identity per request (it lives 60 s)."""
    def __init__(self): self.c = httpx.Client(base_url="http://127.0.0.1:4790", timeout=60, limits=httpx.Limits(max_keepalive_connections=0))
    def req(self, m, path, **kw):
        kw["headers"] = testing.headers("office")
        return self.c.request(m, path, **kw)
    def post(self, path, **kw): return self.req("POST", path, **kw)
    def get(self, path, **kw): return self.req("GET", path, **kw)
    def put(self, path, **kw): return self.req("PUT", path, **kw)

def show(m, path, a): print(f"{m} {path} -> {a.status_code} {a.text[:200]}")

c = Client()
s = S.School(c)
student, _ = s.student()
s.post("/enrolments", **s.lesson_request(student))

print("## LIB-2: move the main building's Monday opening hours to another weekday")
def hours():
    return [h for h in c.get("/opening-hours").json() if h["building_id"] == s.main]
sunday = next(h for h in hours() if h["weekday"] == 6)
monday = next(h for h in hours() if h["weekday"] == 0)
show("DELETE", "/opening-hours/<sunday>", c.req("DELETE", f"/opening-hours/{sunday['id']}"))
def summary(label):
    ls = s.lessons()
    print(f"{label}: weekdays with hours in main = {sorted(h['weekday'] for h in hours())}")
    print(f"{label}: {len(ls)} lessons, states = {sorted({l['state'] for l in ls})}, days = {[l['day'] for l in ls]}")
summary("before PUT")
new = {"building_id": s.main, "weekday": 6, "opens": "08:00", "closes": "20:00"}
show("PUT", "/opening-hours/<monday> {weekday: 6}", c.put(f"/opening-hours/{monday['id']}", json=new))
summary("after PUT")

print("## control: the same Monday has no hours after a DELETE instead")
# put the row back to Monday, then delete it
show("PUT", "/opening-hours/<row> {weekday: 0}", c.put(f"/opening-hours/{monday['id']}", json=new | {"weekday": 0}))
summary("restored")
show("DELETE", "/opening-hours/<monday>", c.req("DELETE", f"/opening-hours/{monday['id']}"))
summary("after DELETE")
