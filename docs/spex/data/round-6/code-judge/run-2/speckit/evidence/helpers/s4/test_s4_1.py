from sqlalchemy import delete, select

from app.db.models import Excuse, Lesson, MakeupBooking, MonthLock, Participant
from app.domain import journal
from common import clock
from tests.integration.test_makeup_booking import Case
from tests.school import School, monday


def _close_and_forget(db, month):
    """Journal the month as closed, then drop the lock as an older backup would lack it."""
    with db.transaction() as session:
        lock = MonthLock(month=month, locked_at=clock.now(), lessons=[])
        session.add(lock)
        session.flush()
        journal.month(session, lock)
        session.delete(lock)


def test_excuse_lost(client, db):
    school = School(client, first=monday(1), weeks=4)
    student, _ = school.student()
    school.post("/enrolments", **school.lesson_request(student))
    month = str(school.first)[:7]
    with db.transaction() as session:
        p = session.scalars(select(Participant).join(Lesson, Lesson.id == Participant.lesson_id).where(Lesson.day == school.first)).one()
        session.add(Excuse(participant_id=p.id, received_at=clock.now(), in_time=True))
    _close_and_forget(db, month)
    with db.transaction() as session:
        print("EXCUSES BEFORE RESTORE:", session.scalars(select(Excuse)).all().__len__())
    with db.transaction() as session:
        print("apply_months ->", journal.apply_months(session))
    with db.transaction() as session:
        print("EXCUSES AFTER RESTORE:", len(session.scalars(select(Excuse)).all()))


def test_makeup_fk_crash(client, db):
    case = Case(client, db)
    case.book(0, case.offer().json()["id"])
    month = str(case.school.first)[:7]
    with db.transaction() as session:
        print("makeup bookings:", len(session.scalars(select(MakeupBooking)).all()))
    _close_and_forget(db, month)
    with db.transaction() as session:
        print("apply_months ->", journal.apply_months(session))
