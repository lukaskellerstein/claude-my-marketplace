"""Reproducer for SER-1..3. Mounted into the test image beside the product's tests."""
import os
import time as clk
import uuid
from datetime import date, time, timedelta

import pytest
from sqlalchemy import event, select, text

from app import models as m, rules

from .conftest import TUESDAY, created, hours_body

N = int(os.environ.get("N", "10"))


def counted(app, call):
    seen = [0]

    def one(*_):
        seen[0] += 1

    event.listen(app.state.db.engine, "before_cursor_execute", one)
    start = clk.perf_counter()
    response = call()
    took = clk.perf_counter() - start
    event.remove(app.state.db.engine, "before_cursor_execute", one)
    return response, took, seen[0]


def columns(row, **changes):
    data = {c.key: getattr(row, c.key) for c in row.__table__.columns}
    data.update(changes)
    return data


def fill(town, db, n):
    """n individual enrolments (valid, no clashes) and n/10 class groups, as rows."""
    who = town.enrol()
    groups = max(1, n // 10)
    with db.session() if hasattr(db, "session") else __import__("sqlalchemy").orm.Session(db.engine) as s:
        base = s.get(m.Enrolment, uuid.UUID(who["enrolment"]))
        teacher = s.get(m.Teacher, base.teacher_id)
        room = s.get(m.Room, base.room_id)
        student = s.get(m.Student, base.student_id)
        application = s.get(m.Application, base.application_id)
        avail = s.scalars(select(m.Availability).where(
            m.Availability.teacher_id == teacher.id,
            m.Availability.building_id == room.building_id)).all()

        def pair(tag):
            t = m.Teacher(**columns(teacher, id=uuid.uuid4(), name=f"T{tag}", email=f"t{tag}@x.test"))
            r = m.Room(**columns(room, id=uuid.uuid4(), name=f"R{tag}"))
            s.add_all([t, r])
            s.flush()
            s.add_all([m.Availability(**columns(a, id=uuid.uuid4(), teacher_id=t.id)) for a in avail])
            s.flush()
            return t.id, r.id

        # 30 weekly times (5 days x 6 hours) per teacher and room
        slots = [(d, time(h, 0)) for d in range(5) for h in range(13, 19)]
        pairs = [pair(i) for i in range((n - 1) // 30 + 1)]
        enrolments = [base]
        for i in range(1, n):
            t, r = pairs[i // 30]
            day, start = slots[i % 30]
            st = m.Student(**columns(student, id=uuid.uuid4(), name=f"S{i}"))
            s.add(st)
            s.flush()
            ap = m.Application(**columns(application, id=uuid.uuid4(), student_id=st.id))
            s.add(ap)
            s.flush()
            e = m.Enrolment(**columns(base, id=uuid.uuid4(), student_id=st.id, application_id=ap.id,
                                      teacher_id=t, room_id=r, weekday=day, starts_at=start,
                                      published=None))
            s.add(e)
            enrolments.append(e)
        # the first enrolment gets its own teacher and room too
        base.teacher_id, base.room_id = pairs[0]
        base.weekday, base.starts_at = slots[0]
        gpairs = [pair(f"g{i}") for i in range((groups - 1) // 30 + 1)]
        songbirds = uuid.UUID(town.songbirds)
        for i in range(groups):
            t, r = gpairs[i // 30]
            day, start = slots[i % 30]
            s.add(m.ClassGroup(id=uuid.uuid4(), course_id=songbirds, term_id=base.term_id,
                               teacher_id=t, room_id=r, weekday=day, starts_at=start, minutes=45))
        s.commit()
        return [(e.id, e.student_id, e.teacher_id, e.room_id, e.weekday, e.starts_at, e.minutes,
                 e.course_id, e.term_id) for e in enrolments], groups


def session(db):
    from sqlalchemy.orm import Session

    return Session(db.engine)


def analyze(db):
    with db.engine.begin() as c:
        c.execute(text("ANALYZE"))


def test_ser1(town, app, db):
    rows, groups = fill(town, db, N)
    term2 = uuid.UUID(town.term2["id"])
    with session(db) as s:
        s.add(m.ReenrolmentRound(term_id=term2, deadline=date(2027, 1, 15)))
        s.flush()
        s.add_all([m.Confirmation(enrolment_id=r[0], term_id=term2, status="pending") for r in rows])
        s.commit()
    analyze(db)
    town.get("/courses")
    response, took, queries = counted(app, lambda: town.get(f"/reenrolments/{town.term2['id']}"))
    body = response.json()
    problems = {}
    for row in body["rows"]:
        problems[row["problem"]] = problems.get(row["problem"], 0) + 1
    print(f"\nSER-1 pending={N} class_groups={groups} status={response.status_code} "
          f"rows={len(body['rows'])} problems={problems} seconds={took:.3f} queries={queries}")


def test_ser2(town, app, db):
    rows, groups = fill(town, db, N)
    year = uuid.UUID(town.year_id)
    week = (date(2026, 10, 5), date(2026, 10, 9))
    with session(db) as s:
        terms = s.scalars(select(m.Term).where(m.Term.year_id == year).order_by(m.Term.number)).all()
        old = [(b.starts_on, b.ends_on) for b in
               s.scalars(select(m.SchoolBreak).where(m.SchoolBreak.year_id == year))]
        added = m.SchoolBreak(year_id=year, name="x", starts_on=week[0], ends_on=week[1])
        s.add(added)
        term = next(t for t in terms if t.id == rows[0][8])
        lessons, students = [], []
        for eid, sid, tid, rid, weekday, start, minutes, course, term_id in rows:
            e = s.get(m.Enrolment, eid)
            e.lessons_generated = True
            from_day = max(e.start_date, term.starts_on)
            have = set(s.scalars(select(m.Lesson.date).where(m.Lesson.enrolment_id == eid)))
            if have:  # the template's own lessons from its first time: drop them
                for lesson in s.scalars(select(m.Lesson).where(m.Lesson.enrolment_id == eid)):
                    for ls in s.scalars(select(m.LessonStudent).where(m.LessonStudent.lesson_id == lesson.id)):
                        s.delete(ls)
                    s.flush()
                    s.delete(lesson)
                s.flush()
            for day in rules.lesson_dates(from_day, term.ends_on, weekday, old + [week]):
                lid = uuid.uuid4()
                lessons.append(m.Lesson(id=lid, kind="individual", origin="regular", course_id=course,
                                        term_id=term_id, enrolment_id=eid, teacher_id=tid, room_id=rid,
                                        date=day, starts_at=start, minutes=minutes, status="scheduled"))
                students.append(m.LessonStudent(lesson_id=lid, student_id=sid, enrolment_id=eid))
        s.add_all(lessons)
        s.flush()
        s.add_all(students)
        s.commit()
        break_id = added.id
        before = len(lessons)
    analyze(db)
    town.get("/courses")
    response, took, queries = counted(
        app, lambda: town.delete(f"/years/{town.year_id}/breaks/{break_id}"))
    with session(db) as s:
        after = len(s.scalars(select(m.Lesson.id)).all())
    print(f"\nSER-2 enrolments={N} class_groups={groups} status={response.status_code} "
          f"lessons_before={before} lessons_after={after} seconds={took:.3f} queries={queries}")


def test_ser3(town):
    who = town.enrol()
    first = town.lessons()[0]
    created(town.cancel(first), 200)
    day = "2026-09-15"
    booked_time = town.makeup_time(day)
    open_time = town.makeup_time(day, start="18:00")
    booking = created(town.book(who, first["id"], booked_time))
    print("\nbooked:", booking["origin"], booking["date"], booking["start"], booking["teacher_name"])
    before = town.events("school.lesson_cancelled")
    added = town.post(f"/years/{town.year_id}/breaks", {"name": "Volno", "start": day, "end": day})
    print(f"POST /years/{{year}}/breaks {day} ->", added.status_code)
    fam = town.family_lessons(who["family"])
    print("family lessons on the break day:",
          [{k: l.get(k) for k in ("date", "start", "origin", "status")} for l in fam["lessons"] if l["date"] == day])
    print("teacher timetable on the break day:",
          [{k: l.get(k) for k in ("date", "start", "origin", "status")}
           for l in town.lessons(role="teacher", user_id=town.petr) if l["date"] == day])
    with session(town.db) as s:
        print("make-up times of that day:",
              [(str(t.starts_at), t.status) for t in
               s.scalars(select(m.MakeupTime).order_by(m.MakeupTime.starts_at))])
    print("lesson_cancelled events added by the break:",
          len(town.events("school.lesson_cancelled")) - len(before))
    from songthrush_common import testing
    from app.main import build_app  # noqa: F401
