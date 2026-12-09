import sys, types, time, uuid, copy
# stub pytest so the tree's own test helpers can be imported
pt = types.ModuleType("pytest"); pt.fixture = lambda *a, **k: (a[0] if a and callable(a[0]) else (lambda f: f)); sys.modules["pytest"] = pt
sys.path.insert(0, "/tmp/t")
import conftest as C
from app.config import Settings
from app.main import build_app
from app.models import ClassGroup, Enrolment, Confirmation, Course
from songthrush_common import testing, clock
from songthrush_common.db import Database
from songthrush_common.migrations import run_migrations
from sqlalchemy import select, event, text, create_engine

N_GROUPS = int(sys.argv[1]); N_ROWS = int(sys.argv[2])
import os
os.environ["TEST_DATABASE_URL"] = "postgresql+psycopg://school:school-dev@school-db:5432/postgres"
url = testing.fresh_database("repro_s6")
run_migrations(url, "/srv/migrations")
db = Database(url)
app = build_app(Settings(database_url=url, nats_url=testing.UNREACHABLE_NATS))
with clock.freeze(C.NOW):
    town = C.Town(app, db)
    town.prices()
    who = town.enrol(1)
    g = town.group()
    r = town.put(f"/reenrolments/{town.term2['id']}", {"deadline": "2027-01-15"}); assert r.status_code == 200, r.text
    # scale: clone groups and pending confirmations directly in the database
    with db.session() if hasattr(db, "session") else db.engine.begin() as s:
        pass
    from sqlalchemy.orm import Session
    with Session(db.engine) as s:
        grp = s.get(ClassGroup, uuid.UUID(g["id"]))
        for i in range(N_GROUPS - 1):
            c = ClassGroup(**{k: getattr(grp, k) for k in grp.__table__.columns.keys() if k != "id"}); s.add(c)
        enr = s.get(Enrolment, uuid.UUID(who["enrolment"]))
        conf = s.scalars(select(Confirmation)).one()
        for i in range(N_ROWS - 1):
            e = Enrolment(**{k: getattr(enr, k) for k in enr.__table__.columns.keys() if k != "id"}); s.add(e); s.flush()
            s.add(Confirmation(enrolment_id=e.id, term_id=conf.term_id, group_id=conf.group_id, status="pending"))
        s.commit()
    count = [0]
    @event.listens_for(app.state.db.engine, "before_cursor_execute")
    def _c(*a, **k): count[0] += 1
    t = time.perf_counter()
    resp = town.get(f"/reenrolments/{town.term2['id']}")
    dt = time.perf_counter() - t
    print(f"groups={N_GROUPS} rows={N_ROWS} status={resp.status_code} rows_returned={len(resp.json().get('rows', []))} queries={count[0]} seconds={dt:.2f}")
