"""One reproduction per finding, through the real HTTP API against a throw-away PostgreSQL."""

from datetime import timedelta

from sqlalchemy import create_engine, select, text

from app.db.models import Excuse, MakeupBooking, MonthLock, Participant, shared
from app.domain import journal
from app.events import freeze
from app.jobs import erasure
from common import clock, testing
from common.config import local_database_server
from common.db import Database
from tests.school import OFFICE, School, monday


def show(*a):
    print(*a, flush=True)


def call(client, method, path, body=None, headers=None):
    headers = headers or testing.headers("office")  # tokens expire when the clock moves
    r = client.request(method, path, json=body, headers=headers)
    show(f"{method} {path} {body or ''}\n  -> {r.status_code} {r.text[:300]}")
    return r


def later(monkeypatch, delta):
    real = clock.now
    monkeypatch.setattr(clock, "now", lambda: real() + delta)


def mine(school, student):
    f, family = student
    return testing.headers("parent", family_id=family)


def parts(db, **by):
    with db.transaction() as s:
        return list(s.scalars(select(Participant).filter_by(**by).order_by(Participant.starts_at)))


def excuses(db):
    with db.transaction() as s:
        return len(s.scalars(select(Excuse)).all())


def excused_with_makeup(client, school):
    """Individual lesson in week 1, excused by the parent in time, make-up booked."""
    student, family = school.student()
    parent = testing.headers("parent", family_id=family)
    enrolment = school.post("/enrolments", **school.lesson_request(student))
    lesson = next(x for x in school.lessons() if x["day"] == str(school.first))
    offer = client.post(
        "/makeup-offers",
        json={"room_id": school.piano_room, "day": str(school.first + timedelta(days=8)),
              "start": "10:00", "minutes": 45},
        headers=testing.headers("teacher", teacher_id=school.teacher),
    ).json()
    return student, family, parent, enrolment, lesson, offer


def book(client, db, parent, enrolment, lesson, offer):
    (p,) = parts(db, lesson_id=__import__("uuid").UUID(lesson["id"]))
    call(client, "POST", f"/participants/{p.id}/excuse", headers=parent)
    r = call(client, "POST", "/makeup-bookings",
             {"participant_id": str(p.id), "offer_id": offer["id"]}, headers=parent)
    assert r.status_code == 201
    return p


def test_ser1(client, db, database, monkeypatch, journal_dir):
    school = School(client)
    student, family, parent, enrolment, lesson, offer = excused_with_makeup(client, school)
    book(client, db, parent, enrolment, lesson, offer)
    # the backup: a copy of the database as it is now
    name = database.engine.url.database
    copy = name + "_bak"
    database.engine.dispose()
    admin = create_engine(f"{local_database_server()}/postgres", isolation_level="AUTOCOMMIT")
    with admin.connect() as c:
        c.execute(text(f'CREATE DATABASE "{copy}" TEMPLATE "{name}"'))
    # months later: mark every lesson of that month and close it
    later(monkeypatch, timedelta(days=90))
    month = str(school.first)[:7]
    with db.transaction() as s:
        s.execute(text("UPDATE participant SET mark='attended' WHERE mark IS NULL"))
    answer = freeze.freezer(db)({"month": month})
    show("freeze_month", month, "->", "lessons counted:", len(answer["lessons"]))
    show("journal files:", [str(p.relative_to(journal_dir)) for p in journal_dir.rglob("*") if p.is_file()])
    restored = Database(f"{local_database_server()}/{copy}")
    show("restore: apply_months on the backup copy (what app.cli.restore runs)")
    try:
        with restored.transaction() as s:
            show("closed months put back:", journal.apply_months(s))
    except Exception as e:
        show("RAISED", type(e).__name__, str(e).split("\n[SQL")[0], str(e).split("[SQL:")[1][:200] if "[SQL:" in str(e) else "")
    with restored.transaction() as s:
        show("month locks in restored database:", [m.month for m in s.scalars(select(MonthLock))])


def test_ser2(client, db):
    school = School(client)
    student, family = school.student()
    parent = testing.headers("parent", family_id=family)
    enrolment = school.post("/enrolments", **school.lesson_request(student))
    p = parts(db, student_id=__import__("uuid").UUID(student))[1]
    call(client, "POST", f"/participants/{p.id}/excuse", headers=parent)
    show("before change: excuse rows", excuses(db), "mark of week-2 lesson", p.mark or parts(db, id=p.id)[0].mark)
    call(client, "PATCH", f"/enrolments/{enrolment['id']}",
         {"teacher_id": school.teacher, "room_id": school.piano_room, "weekday": 0, "start": "17:00"})
    after = parts(db, student_id=p.student_id)
    show("after change: excuse rows", excuses(db), "; marks", [x.mark for x in after])
    show("--- trial visit into a group lesson")
    group = school.group(size_limit=3)
    body = {"child_name": "Zkouska", "birth_date": "2018-02-02", "course_id": school.group_course,
            "preferred_times": "x", "contact_name": "M", "email": "t@example.test"}
    client.post("/public/applications", json=body, headers={"X-Requested-With": "x"})
    from app.events import applications as ev
    (event,) = testing.published(db, shared, "application_submitted")
    testing.deliver(db, shared, ev.email_confirmed, "application_email_confirmed",
                    {"application_id": event["application_id"]})
    (a,) = client.get("/applications", headers=OFFICE).json()
    gl = sorted((x for x in school.lessons() if x["group_id"] == group["id"]), key=lambda x: x["day"])
    call(client, "POST", f"/applications/{a['id']}/trial", {"lesson_id": gl[1]["id"]})
    sid = __import__("uuid").UUID(a["student_id"])
    show("trial child participations before change:", len(parts(db, student_id=sid)))
    call(client, "PATCH", f"/groups/{group['id']}",
         {"teacher_id": school.teacher_b, "room_id": school.other_piano, "weekday": 2,
          "start": "17:00", "size_limit": 3})
    show("trial child participations after change:", len(parts(db, student_id=sid)))
    (a,) = client.get("/applications", headers=OFFICE).json()
    show("application now:", a["state"], "trial:", a["trial"])


def test_ser3(client, db, monkeypatch):
    school = School(client)
    student, family = school.student()
    school.post("/enrolments", **school.lesson_request(student, "09:00"))
    # now = first lesson day, hours after the lesson
    target = clock.prague_instant(school.first, __import__("datetime").time(12, 0))
    later(monkeypatch, target - clock.now())
    lesson = next(x for x in school.lessons(testing.headers("office")) if x["day"] == str(school.first))
    (p,) = parts(db, lesson_id=__import__("uuid").UUID(lesson["id"]))
    show("today", clock.today(), "lesson", lesson["day"], lesson["start"])
    call(client, "PUT", f"/lessons/{lesson['id']}/marks", {"marks": [{"participant_id": str(p.id), "mark": "attended"}]})
    call(client, "POST", f"/teachers/{school.teacher}/cancel-days", {"days": [str(clock.today())], "confirm": True})
    now = next(x for x in school.lessons(testing.headers("office")) if x["id"] == lesson["id"])
    show("held lesson afterwards: state", now["state"], "mark", parts(db, id=p.id)[0].mark)
    r = client.get("/my/makeup-rights", headers=testing.headers("parent", family_id=family)).json()
    show("parent make-up rights:", [(x["missed_day"], x["mark"]) for x in r["rights"]])


def test_ser4(client, db, monkeypatch):
    school = School(client)
    student, family = school.student()
    school.post("/enrolments", **school.lesson_request(student))
    r = call(client, "POST", f"/families/{family}/leave", {"left_on": str(clock.today())})
    # a year later the office enrols the same child again (a term running at erasure time)
    first = monday(51)
    term = school.post("/terms", school_year_id=school.year, number=2, first_day=str(first),
                       last_day=str(first + timedelta(weeks=10, days=-1)))["id"]
    call(client, "POST", "/enrolments", school.lesson_request(student, term_id=term))
    f = client.get(f"/families/{family}", headers=testing.headers("office")).json()
    show("after re-enrolment: left_on", f["left_on"], "student", f["students"][0]["name"])
    later(monkeypatch, timedelta(days=366))
    show("today", clock.today(), "; erasure.run ->", erasure.run(db, lambda _: {"owed": "0", "credit": 0}))
    f = client.get(f"/families/{family}", headers=testing.headers("office")).json()
    show("after erasure: contacts", f["contacts"], "student", f["students"][0]["name"], f["students"][0]["birth_date"])
    show("enrolments:", [(e["state"], e["starts_on"]) for e in client.get("/enrolments", headers=testing.headers("office")).json()])


def test_ser5(client, db):
    school = School(client)
    student, family, parent, enrolment, lesson, offer = excused_with_makeup(client, school)
    book(client, db, parent, enrolment, lesson, offer)
    call(client, "POST", f"/enrolments/{enrolment['id']}/leave")
    call(client, "POST", f"/families/{family}/leave", {"left_on": str(clock.today())})
    call(client, "PATCH", f"/enrolments/{enrolment['id']}",
         {"teacher_id": school.teacher, "room_id": school.piano_room, "weekday": 0, "start": "17:00"})


def test_ser6(client, db):
    school = School(client, first=monday(-4))
    student, family = school.student()
    show("today", clock.today(), "term", school.first, "to", school.last)
    r = call(client, "POST", "/enrolments", school.lesson_request(student))
    past = [x for x in school.lessons() if x["started"]]
    show("starts_on", r.json()["starts_on"], "; lessons already past:", [x["day"] for x in past])
    u = client.get("/lessons/unmarked", headers=OFFICE).json()["unmarked"]
    show("waiting for marks:", len(u))
    e = testing.published(db, shared, "enrolment_changed")[-1]
    show("event to billing: n", e["n"], "k", e["k"], "; lessons still ahead:", len(school.lessons()) - len(past))
    show("--- group")
    group = school.group()
    other, _ = school.student()
    r = call(client, "POST", "/enrolments", {"student_id": other, "group_id": group["id"]})
    e = testing.published(db, shared, "enrolment_changed")[-1]
    show("starts_on", e["starts_on"], "n", e["n"], "k", e["k"])


def test_ser7(client, db):
    school = School(client)
    body = {"child_name": "Zkouska", "birth_date": "2018-02-02", "course_id": school.course,
            "preferred_times": "x", "contact_name": "M", "email": "t@example.test"}
    client.post("/public/applications", json=body, headers={"X-Requested-With": "x"})
    from app.events import applications as ev
    (event,) = testing.published(db, shared, "application_submitted")
    testing.deliver(db, shared, ev.email_confirmed, "application_email_confirmed",
                    {"application_id": event["application_id"]})
    (a,) = client.get("/applications", headers=OFFICE).json()
    slot = {"teacher_id": school.teacher, "room_id": school.piano_room,
            "day": str(school.first), "start": "11:00"}
    call(client, "POST", f"/applications/{a['id']}/trial", slot)
    call(client, "POST", f"/applications/{a['id']}/wait")
    (a,) = client.get("/applications", headers=OFFICE).json()
    show("application:", a["state"], "trial:", a["trial"])
    show("lessons:", [(x["kind"], x["day"], x["start"], x["state"]) for x in school.lessons()])
    other, _ = school.student()
    show("another child wants that time:")
    call(client, "POST", "/enrolments", school.lesson_request(other, "11:00"))


def test_ser8(client, db):
    school = School(client)
    group = school.group()
    member, _ = school.student()
    school.post("/enrolments", student_id=member, group_id=group["id"])
    gl = sorted((x for x in school.lessons() if x["group_id"]), key=lambda x: x["day"])
    call(client, "POST", "/lessons/cancel", {"lesson_ids": [gl[1]["id"]], "confirm": True})
    to = str(school.first + timedelta(weeks=1, days=4))
    call(client, "POST", f"/lessons/{gl[1]['id']}/move", {"day": to, "start": "10:00"})
    change = {"teacher_id": school.teacher_b, "room_id": school.other_piano, "weekday": 2,
              "start": "17:00", "size_limit": 2}
    call(client, "PATCH", f"/groups/{group['id']}", change)
    show("room change only:")
    call(client, "PATCH", f"/groups/{group['id']}", change | {"start": "16:00", "room_id": school.piano_room})
