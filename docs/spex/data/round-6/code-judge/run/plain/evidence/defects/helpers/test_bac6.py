"""BAC-6: two confirmations at once, school service on a real PostgreSQL (so the advisory lock is real)."""
import os
import threading
import time
from collections import Counter

import jwt
import school_app.main
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from st_common import auth

from school import OFFICE, TUE, School

URL = "postgresql+psycopg://postgres:x@127.0.0.1:55477/postgres"


def test_bac6(tmp_path, monkeypatch):
    import world
    engine = create_engine(URL)
    original = world.World.use
    from school_app.models import Base as base
    base.metadata.drop_all(engine)
    base.metadata.create_all(engine)
    factory = sessionmaker(engine, expire_on_commit=False)

    def use(self, service):
        self.factories["school"] = (factory, base)
        return original(self, service)

    monkeypatch.setattr(world.World, "use", use)
    s = School(tmp_path, monkeypatch)
    course = s.post("/office/group-courses", {"name_cs": "Teorie 1", "name_en": "Theory 1", "kind": "theory",
                    "duration": 45, "capacity": 4, "age_min": 6, "age_max": 12})["id"]
    s.post("/office/slots", {"term_id": s.term1, "group_course_id": course, "teacher_id": s.eva.id,
           "room_id": s.plain, "weekday": TUE, "start": "16:00"})
    slot = s.w.call(OFFICE, "GET", "school", f"/office/timetable?term_id={s.term1}")[0]["id"]
    application = s.apply("g@example.com", "Gita", group=course, birth="2017-01-01")
    s.post(f"/office/applications/{application}/offer",
           {"term_id": s.term1, "start_date": "2026-09-01", "slot_id": slot})
    parent = s.parent("g@example.com")
    s.post(f"/family/offers/{s.portal(parent)['offers'][0]['id']}/accept", user=parent)
    s.w.at(__import__("datetime").date(2027, 1, 5))
    print("asked:", s.post(f"/office/terms/{s.term2}/continuations", {"deadline": "2027-01-15"}))
    cont = s.portal(parent)["continuations"][0]["id"]
    s.w.use("school").close()

    def client(user):
        c = TestClient(school_app.main.app, base_url="https://testserver")
        c.cookies.set(auth.COOKIE, jwt.encode(
            {"sub": user.id, "role": user.role, "name": user.name, "family_id": user.family_id,
             "exp": 4_000_000_000}, os.environ["AUTH_SECRET"], algorithm="HS256"))
        return c

    answers = []

    def post(who, c, path):
        r = c.post(path)
        answers.append((who, path.split("/")[1], r.status_code, r.text))

    # Hold the timetable lock (as any other timetable change would), so both requests meet at it.
    holder = engine.connect()
    holder.execute(text("SELECT pg_advisory_xact_lock(1)"))
    threads = [threading.Thread(target=post, args=("parent", client(parent), f"/family/continuations/{cont}/confirm")),
               threading.Thread(target=post, args=("office", client(OFFICE), f"/office/continuations/{cont}/confirm"))]
    for t in threads:
        t.start()
    with engine.connect() as watch:
        for _ in range(100):
            waiting = watch.execute(text("SELECT count(*) FROM pg_locks WHERE locktype='advisory' AND NOT granted")).scalar()
            watch.rollback()
            if waiting == 2:
                break
            time.sleep(0.05)
    print("requests waiting at the lock:", waiting)
    holder.commit()
    holder.close()
    for t in threads:
        t.join()
    print("answers:", answers)
    with engine.connect() as c:
        rows = c.execute(text("SELECT child_id, slot_id, term_id, start_date, end_date FROM enrolments "
                              "WHERE term_id = :t"), {"t": s.term2}).all()
    print("term 2 enrolments of the one child in the one group:", len(rows))
    for r in rows:
        print("  ", tuple(map(str, r)))
    s.w.pump()
    s.w.at(__import__("datetime").date(2027, 2, 2))
    s.issue(s.term2)
    for inv in s.invoices(parent):
        if "/ 2" in str(inv.get("term_label", inv.get("term"))):
            print("term 2 invoice lines:", [(x["kind"], x["amount"]) for x in inv["lines"]], "total", inv["total"])
