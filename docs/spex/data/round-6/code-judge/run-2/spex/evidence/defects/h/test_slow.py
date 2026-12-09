import time
from datetime import date
from sqlalchemy import event, select
from songthrush.school import months, rentals
from songthrush.school.models import *

def timed(world, fn):
    eng = world.app("school").state.sessions.kw["bind"] if False else None

def run(db, fn):
    n = [0]
    eng = db.get_bind()
    def cnt(*a, **k): n[0] += 1
    event.listen(eng, "before_cursor_execute", cnt)
    t = time.perf_counter(); fn(); dt = time.perf_counter() - t
    event.remove(eng, "before_cursor_execute", cnt)
    return n[0], dt

def test_months(world):
    world.app("school")
    for size in (20, 2000):
        with world.db("school") as db:
            db.execute(Lesson.__table__.delete())
            if db.get(Staff,"t1") is None: db.add(Staff(id="t1", email="t@e", name="T", role="teacher", active=True, phone="", instruments=[], groups=[], hours=[]))
            for i in range(size):
                db.add(Lesson(weekly_id=1, date=date(2020,1,1+i%28), start="10:00", end="10:45", teacher_id="t1", room_id=1, status="planned"))
            db.add(WeeklyLesson(id=1, year=2019, term=2, weekday=0, start="10:00", end="10:45", teacher_id="t1", room_id=1, instrument_id=1, group_id=None)) if db.get(WeeklyLesson,1) is None else None
            db.flush()
            q, dt = run(db, lambda: months.count(db, date(2020,1,1), date(2020,1,31), 1e12))
            print(f"S3-3 months.count lessons={size} queries={q} seconds={dt:.4f}")

def test_rentals(world):
    world.app("school")
    for size in (20, 2000):
        with world.db("school") as db:
            db.execute(Rental.__table__.delete())
            if db.get(Instrument, 1) is None:
                db.add(Instrument(id=1, name="Violin", needs="none"))
            if db.get(RentalInstrument, 1) is None:
                db.add(RentalInstrument(id=1, number="V1", instrument_id=1, size="", condition="good"))
            if db.get(Student, 1) is None:
                db.add(Student(id=1, family_id=1, name="K", birth_date=date(2015,1,1), photo=False))
            for i in range(size):
                db.add(Rental(rental_instrument_id=1, student_id=1, year=2019, term=1, rented_on=date(2019,9,1), returned_on=date(2019,12,1), returned_condition="good", keep=0, reason=""))
            db.flush()
            q, dt = run(db, lambda: rentals.list_rentals(db))
            print(f"S3-4 list_rentals rentals={size} queries={q} seconds={dt:.4f}")
