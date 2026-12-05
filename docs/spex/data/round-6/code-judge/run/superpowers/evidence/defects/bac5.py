from bac_common import *
from st_identity import main, models, service

idb = db("identity", models)
with idb.session() as s:
    service.create_staff(s, "office@example.com", "Office", "office", "first-password-1")
app = main.create(idb)
a, b = TestClient(app), TestClient(app)
for n, c in (("browser A", a), ("browser B", b)):
    print(n, end=": "); call(c, "POST", "/api/identity/login", json={"email": "office@example.com", "password": "first-password-1"})
print("cookies differ:", a.cookies["st_session"] != b.cookies["st_session"])
print("browser A", end=": "); call(a, "POST", "/api/identity/password", json={"old": "first-password-1", "new": "second-password-2"})
r = b.get("/api/identity/me")
print("browser B (old session) GET /api/identity/me ->", r.status_code, r.text)
r = b.get("/internal/session")
print("browser B GET /internal/session (gateway check) -> X-Role:", r.headers.get("x-role"))
