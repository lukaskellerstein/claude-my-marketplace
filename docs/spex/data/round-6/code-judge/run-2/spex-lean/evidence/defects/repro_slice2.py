import sys
sys.path.insert(0, "/Users/lukaskellerstein/.cache/spex-bench/round-6/judge-2/spex-lean/clean/backend/tests")
import pytest
from timetabled import Timetabled
from world import World
from school.models import ClosedMonth, Student, Lesson
from sqlalchemy import select


@pytest.fixture
def school(tmp_path):
    w = World(tmp_path)
    w.at("2026-08-20T09:00")
    s = Timetabled(w).build()
    w.at("2026-09-08T09:00")
    return s


def test_s2_1(school):
    school.place("Anna")  # Mondays 14:00
    school.place("Ben", weekday=5, start="10:00", room="piano")  # Saturdays
    app = school.world.apps["school"]
    with app.state.sessions() as s:
        print("ALL", [(l.date.isoformat(), str(l.start), l.status) for l in s.scalars(select(Lesson)) if "2026-09-24" <= l.date.isoformat() <= "2026-10-05"])
    with app.state.sessions.begin() as s:
        s.add(ClosedMonth(month="2026-09"))
    r = school.office.post(f"/teachers/{school.teachers['t1']}/ill",
                           {"first": "2026-09-26", "last": "2026-10-03"}, expect=None) if False else None
    resp = school.office.http.post(f"/teachers/{school.teachers['t1']}/ill",
        json={"first": "2026-09-26", "last": "2026-10-03"},
        headers={"X-Auth-Token": __import__("common.auth", fromlist=["x"]).make_token(school.office.principal, "test-secret-test-secret-test-secret-1234")})
    print("ILL STATUS", resp.status_code, resp.text)
    with app.state.sessions() as s:
        rows = [(l.date.isoformat(), l.status) for l in s.scalars(select(Lesson).where(Lesson.teacher_id == school.teachers['t1'], Lesson.date >= __import__('datetime').date(2026,9,28), Lesson.date <= __import__('datetime').date(2026,10,3)))]
    print("LESSONS", sorted(rows))


def test_s2_2(school):
    fam = school.office.post("/families", {"name": "N", "parents": [{"name": "J", "email": "j@x.test"}],
        "students": [{"first_name": "E", "last_name": "N", "birth_date": "2016-05-01"}]})
    sid = fam["students"][0]["id"]
    app = school.world.apps["school"]
    with app.state.sessions.begin() as s:
        s.get(Student, sid).photo_consent = True
    with app.state.sessions() as s:
        print("BEFORE", s.get(Student, sid).photo_consent)
    school.office.put(f"/families/{fam['id']}", {"name": "N", "parents": [{"id": fam["parents"][0]["id"], "name": "J", "email": "j@x.test"}],
        "students": [{"id": sid, "first_name": "E", "last_name": "N", "birth_date": "2016-05-01"}]})
    with app.state.sessions() as s:
        print("AFTER", s.get(Student, sid).photo_consent)


def test_s2_4(school):
    fam = school.office.post("/families", {"name": "N", "parents": [{"name": "A", "email": "a@x.test"}, {"name": "B", "email": "b@x.test"}]})
    a, b = fam["parents"]
    print(fam["parents"])
    from fastapi.testclient import TestClient
    school.office.http = TestClient(school.office.http.app, raise_server_exceptions=False)
    r = school.office.call("PUT", f"/families/{fam['id']}", expect=None if False else 500, json={"name": "N", "parents": [
        {"id": a["id"], "name": "A", "email": "b@x.test"}, {"id": b["id"], "name": "B", "email": "a@x.test"}]})
    print("SWAP STATUS 500 (asserted)")


def test_s2_3(school):
    w = school.world
    w.flush()
    before = len(w.mail())
    school.office.post("/broadcast", {"scope": "all", "subject": "Hello\nBcc: x@evil.test", "body": "hi"})
    for attempt in (1, 2, 3):
        try:
            w.flush()
            print("ATTEMPT", attempt, "flushed ok")
        except Exception as e:
            print("ATTEMPT", attempt, "handler raised", type(e).__name__, e)
    print("EMAILS SENT", len(w.mail()) - before)
    # a later, normal broadcast
    school.office.post("/broadcast", {"scope": "all", "subject": "Normal", "body": "hi"})
    try:
        w.flush()
    except Exception as e:
        print("LATER flush raised", type(e).__name__, e)
    print("EMAILS SENT after normal broadcast", len(w.mail()) - before, [m.split("\n")[1] for m in w.mail()][-3:])
