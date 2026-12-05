"""Time billing_feed.tell (what "send term invoices" runs) on PostgreSQL at 1x and 100x places."""

import sys
import time
from datetime import date, timedelta

from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import Session

from songthrush.common import migrations
from songthrush.school import billing_feed, calendar
from songthrush.school import models as m

port, places, name = sys.argv[1], int(sys.argv[2]), sys.argv[3]
base = f"postgresql+psycopg://postgres:pw@127.0.0.1:{port}/"
with create_engine(base + "postgres", isolation_level="AUTOCOMMIT").connect() as c:
    c.execute(text(f"create database {name}"))
url = base + name
migrations.upgrade("school", url)
engine = create_engine(url)
with Session(engine) as db:
    year = m.SchoolYear(year=2030, term1_start=date(2030, 9, 2), term1_end=date(2031, 1, 31),
                        term2_start=date(2031, 2, 3), term2_end=date(2031, 6, 30), breaks=[])
    db.add(year)
    b = m.Building(name="B", hours=[])
    db.add(b)
    db.flush()
    room = m.Room(building_id=b.id, name="R", size=4, piano=False, grand_piano=False, drum_room=False)
    ins = m.Instrument(name="Violin")
    db.add_all([room, ins, m.Staff(id="t1", role="teacher", name="T", email="t@x", active=True, phone="1", instruments=[], groups=[], hours=[])])
    db.flush()
    days = [d for d in calendar.teaching_days(year)
            if d <= date(2031, 1, 31) and d.weekday() == 0]
    for i in range(places):
        f = m.Family(name=f"F{i}", email=f"f{i}@x", phone="1", language="en", account_id=f"a{i}")
        db.add(f)
        db.flush()
        s = m.Student(family_id=f.id, name=f"S{i}", birth_date=date(2020, 1, 1), photo=False)
        w = m.WeeklyLesson(year=2030, term=1, weekday=0, start="15:00", end="15:45",
                           teacher_id="t1", room_id=room.id, instrument_id=ins.id)
        db.add_all([s, w])
        db.flush()
        db.add(m.Place(weekly_id=w.id, student_id=s.id, starts_on=days[0]))
        lessons = [m.Lesson(weekly_id=w.id, date=d, start="15:00", end="15:45", teacher_id="t1",
                            room_id=room.id, status="planned") for d in days]
        db.add_all(lessons)
        db.flush()
        db.add_all([m.LessonStudent(lesson_id=x.id, student_id=s.id, note="") for x in lessons])
    db.add(m.InvoiceRun(year=2030, term=1, sent_on=date(2030, 8, 20)))
    db.commit()
with engine.connect().execution_options(isolation_level="AUTOCOMMIT") as c:
    c.execute(text("analyze"))
    print("indexes on lessons:",
          [r[0] for r in c.execute(text(
              "select indexname from pg_indexes where tablename='lessons'"))])

count = [0]
event.listen(engine, "before_cursor_execute", lambda *a: count.__setitem__(0, count[0] + 1))
spent = [0.0, 0]
real = billing_feed._first_lesson


def timed(*a):
    t = time.perf_counter()
    r = real(*a)
    spent[0] += time.perf_counter() - t
    spent[1] += 1
    return r


billing_feed._first_lesson = timed
for label, force in (("send (first)", True), ("send again", True)):
    with Session(engine) as db:
        count[0] = 0
        spent[:] = [0.0, 0]
        t = time.perf_counter()
        billing_feed.tell(db, force=force)
        db.commit()
        total = time.perf_counter() - t
    print(f"places={places} lessons={places * len(days)} {label}: {total:.3f} s, "
          f"{count[0]} queries, _first_lesson {spent[1]} calls {spent[0]:.3f} s")
