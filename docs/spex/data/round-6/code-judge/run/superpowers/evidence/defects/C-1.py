# Real school code -> real outbox -> real messages handlers -> real POST /api/messages/bulk
from datetime import date
from fastapi.testclient import TestClient
from sqlalchemy import select
import school_world as w
from st_common import auth, events
from st_common.db import Database
from st_school import calendar, joining, models as sm
from st_messages import handlers, models as mm, main

PG = "postgresql+psycopg://postgres:test@127.0.0.1:55471/"
sdb = Database.fresh(PG + "school", sm.Base)
mdb = Database.fresh(PG + "messages", mm.Base)
app = main.create(mdb)
app.dependency_overrides[auth.staff] = lambda: {"role": "office"}
client = TestClient(app)   # no "with": no bus, no delivery ticker
seen = set()

def sync():
    with sdb.session() as s:
        rows = [(r.event_id, r.type, r.payload) for r in s.scalars(select(events.Outbox).order_by(events.Outbox.id))]
    for r in rows:
        if r[0] not in seen:
            events.dispatch(mdb, handlers.HANDLERS, *r)
            seen.add(r[0])

def bulk(label, **who):
    r = client.post("/api/messages/bulk", json={**who, "subject_cs": "Zprava", "body_cs": "Text",
                                                "subject_en": "News", "body_en": "Text"})
    print(f"{label}: POST /api/messages/bulk {who} -> {r.status_code} {r.json()}")

with sdb.session() as s:
    world = w.World(s)                                   # 20 Aug 2026, year 2026/27
    e = world.enrol(term=world.t2)                        # accepted place in the second term
    old_id, teacher, course = e.id, world.anna.id, world.piano_course.id
    t2 = world.t2.id
    nxt = calendar.create_year(s, "2027/28", (date(2027, 9, 1), date(2028, 1, 31)), (date(2028, 2, 1), date(2028, 6, 30)))
    n1 = calendar.terms(s, nxt.id)[0].id
w.at(date(2027, 6, 10))
with sdb.session() as s:
    print("open_reenrolment:", joining.open_reenrolment(s, t2, n1, date(2027, 8, 15)))
sync()
audiences = [{"audience": "school"}, {"audience": "teacher", "id": teacher}, {"audience": "course", "id": course}]
w.at(date(2027, 6, 20))
for a in audiences: bulk("20 Jun 2027 (old term running)", **a)
w.at(date(2027, 7, 10))
with sdb.session() as s:
    print("school enrolments:", [(x.status, str(x.confirm_by), x.term_id == n1) for x in s.scalars(select(sm.Enrolment))])
with mdb.session() as s:
    print("messages enrolments:", [(x.status, x.term_id == n1) for x in s.scalars(select(mm.Enrolment))])
for a in audiences: bulk("10 Jul 2027 (unconfirmed, confirm_by 15 Aug)", **a)
# control: the same family after it confirms
with sdb.session() as s:
    new = s.scalar(select(sm.Enrolment).where(sm.Enrolment.previous_id == old_id))
    joining.confirm(s, new.id)
sync()
for a in audiences: bulk("control, after confirm", **a)
