"""BAC-5: time the hourly billing_feed.tell() on Postgres 17 at N and 100*N families.
Each family: one student, one individual weekly lesson, 20 dated lessons."""
import sys
import time
from datetime import date, timedelta

from sqlalchemy import create_engine, func, insert, select, text
from sqlalchemy.orm import Session

from songthrush.common import migrations
from songthrush.school import billing_feed
from songthrush.school.models import (Building, BillingTold, Family, Instrument, InvoiceRun, Lesson,
                                      LessonStudent, Place, Room, SchoolYear, Staff, Student,
                                      WeeklyLesson)

admin = create_engine("postgresql+psycopg://postgres:pw@127.0.0.1:{}/postgres".format(sys.argv[1]),
                      isolation_level="AUTOCOMMIT")


def columns(model, **given):
    """Fill the not-null columns without a default."""
    for c in model.__table__.columns:
        if c.name in given or c.nullable or c.default is not None or c.server_default is not None:
            continue
        if c.primary_key and c.type.python_type is int and c.autoincrement is not False:
            continue
        t = c.type.python_type
        given[c.name] = {str: "x", int: 1, bool: False, float: 0.0, dict: {}, list: [],
                         date: date(2026, 1, 1)}.get(t, {})
    return given


def run(n):
    name = f"school_{n}"
    with admin.connect() as c:
        c.execute(text(f"CREATE DATABASE {name}"))
    url = f"postgresql+psycopg://postgres:pw@127.0.0.1:{sys.argv[1]}/{name}"
    migrations.upgrade("school", url)
    engine = create_engine(url)
    start = date(2026, 9, 7)
    with Session(engine) as db:
        def put(model, rows):
            db.execute(insert(model), [columns(model, **r) for r in rows])
        put(SchoolYear, [dict(year=2026, term1_start=date(2026, 9, 1), term1_end=date(2027, 1, 31),
                              term2_start=date(2027, 2, 1), term2_end=date(2027, 6, 30), breaks=[])])
        put(Building, [dict(id=1, name="B", hours=[])])
        put(Room, [dict(id=1, building_id=1, name="R")])
        put(Instrument, [dict(id=1, name="Violin")])
        put(Staff, [dict(id="t", email="t@x", name="T", role="teacher")])
        put(InvoiceRun, [dict(year=2026, term=1, sent_on=date(2026, 8, 20))])
        ids = range(1, n + 1)
        put(Family, [dict(id=i, account_id=f"a{i}", email=f"f{i}@x", name=f"F{i}", phone="1",
                          language="en") for i in ids])
        put(Student, [dict(id=i, family_id=i, name=f"S{i}", birth_date=date(2018, 1, 1),
                           photo=False) for i in ids])
        slot = dict(teacher_id="t", room_id=1, start="15:00", end="15:45")
        put(WeeklyLesson, [dict(id=i, year=2026, term=1, weekday=0, instrument_id=1, **slot)
                           for i in ids])
        put(Place, [dict(id=i, weekly_id=i, student_id=i, starts_on=start) for i in ids])
        lessons = [dict(id=(i - 1) * 20 + k + 1, weekly_id=i, date=start + timedelta(weeks=k),
                        status="planned", **slot) for i in ids for k in range(20)]
        put(Lesson, lessons)
        put(LessonStudent, [dict(id=r["id"], lesson_id=r["id"], student_id=r["weekly_id"], note="")
                            for r in lessons])
        db.commit()
    with engine.connect().execution_options(isolation_level="AUTOCOMMIT") as c:
        c.execute(text("ANALYZE"))
    for label in ("first run (all families told)", "next hourly run (nothing changed)"):
        with Session(engine) as db:
            t = time.perf_counter()
            billing_feed.tell(db)
            db.commit()
            took = time.perf_counter() - t
            told = db.scalar(select(func.count()).select_from(BillingTold))
        print(f"families={n} lessons={n * 20} told={told} {label}: {took:.3f} s", flush=True)
    engine.dispose()


for n in map(int, sys.argv[2:]):
    run(n)
