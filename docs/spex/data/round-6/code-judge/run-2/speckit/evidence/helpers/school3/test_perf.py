import time
from sqlalchemy import event
from app.db.models import Family
from common import clock, testing
from datetime import timedelta
from tests.school import OFFICE, School
from tests.integration.test_joining import apply, confirm, listed, act


class Count:
    def __init__(self, db):
        self.n = 0
        event.listen(db.engine, "before_cursor_execute", self.hit)
    def hit(self, *a):
        self.n += 1


def timed(client, db, path, headers=OFFICE):
    c = Count(db)
    t = time.perf_counter()
    r = client.get(path, headers=headers)
    dt = time.perf_counter() - t
    assert r.status_code == 200, r.text
    return dt, c.n, r.json()


def test_s32_waiting(client, db):
    school = School(client)
    school.group(size_limit=1)
    done = 0
    for size in (10, 1000):
        for i in range(done, size):
            apply(client, school, f"w{i}@example.test", course=school.group_course, name=f"K{i}")
        confirm(db)
        for a in listed(client):
            if a["state"] == "new":
                act(client, a["id"], "wait")
        done = size
        dt, n, body = timed(client, db, "/waiting-lists")
        print(f"S3-2 waiting applications={size}: GET /waiting-lists {dt:.3f}s, {n} SQL statements, rows={sum(len(l['applications']) for l in body)}")


def test_s33_families(client, db):
    school = School(client)
    done = 0
    for size in (10, 1000):
        for i in range(done, size):
            school.post("/families", contacts=[{"name": "R", "email": f"f{i}@example.test"}])
        done = size
        dt, n, body = timed(client, db, "/families")
        print(f"S3-3 families={size}: GET /families {dt:.3f}s, {n} SQL statements, rows={len(body)}")


def test_s34_held(client, db, app, monkeypatch):
    calls = []
    def request(*a, **k):
        calls.append(1)
        time.sleep(0.02)  # assumed 20 ms for one bus round trip to billing
        return {"owed": "1", "credit": 0}
    monkeypatch.setattr(app.state.bus, "request", request)
    School(client)
    done = 0
    for size in (10, 500):
        with db.transaction() as s:
            for i in range(done, size):
                s.add(Family(language="cs", left_on=clock.today() - timedelta(days=800)))
        done = size
        calls.clear()
        t = time.perf_counter()
        r = client.get("/erasure/held", headers=OFFICE)
        dt = time.perf_counter() - t
        print(f"S3-4 due families={size}: GET /erasure/held {r.status_code} {dt:.3f}s, bus requests={len(calls)} (each simulated at 20 ms)")
