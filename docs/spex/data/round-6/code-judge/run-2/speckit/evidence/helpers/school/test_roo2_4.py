from datetime import timedelta

from sqlalchemy import select, func

from app.db.models import Excuse
from common import clock, testing
from tests.school import OFFICE, School, monday


def setup(client, weeks=6):
    school = School(client, weeks=weeks)
    student, family = school.student()
    enrolment = school.post("/enrolments", **school.lesson_request(student))
    return school, student, testing.headers("parent", family_id=family), enrolment


def excuse(client, school, parent, index=1):
    lesson = sorted(school.lessons(), key=lambda x: x["day"])[index]
    pid = lesson["students"][0]["participant_id"]
    a = client.post(f"/participants/{pid}/excuse", headers=parent)
    print(f"parent excuses {lesson['day']} -> {a.status_code} {a.json()}")
    return lesson, pid


def show(school, label):
    print(label)
    for x in sorted(school.lessons(testing.headers("office")), key=lambda x: (x["day"], x["start"])):
        print("  ", x["day"], x["start"], x["kind"], x["state"],
              [s.get("mark") for s in x["students"]])


def excuses(db):
    with db.transaction() as s:
        return s.scalar(select(func.count()).select_from(Excuse))


def change(client, school, enrolment, **kw):
    body = {"teacher_id": school.teacher, "room_id": school.piano_room, "weekday": 0,
            "start": "15:00"} | kw
    a = client.patch(f"/enrolments/{enrolment['id']}", json=body, headers=testing.headers("office"))
    print(f"office PATCH /enrolments {kw} -> {a.status_code}",
          "" if a.status_code < 300 else a.json())
    return a


def test_roo2(client, db):
    school, student, parent, enrolment = setup(client)
    excuse(client, school, parent)
    print("rights before:", len(client.get("/my/makeup-rights", headers=parent).json()["rights"]),
          "excuse rows:", excuses(db))
    show(school, "before")
    change(client, school, enrolment, start="17:00")
    print("rights after:", len(client.get("/my/makeup-rights", headers=parent).json()["rights"]),
          "excuse rows:", excuses(db))
    show(school, "after")


def booked(client, db):
    school, student, parent, enrolment = setup(client)
    lesson, pid = excuse(client, school, parent)
    offer = client.post("/makeup-offers", headers=testing.headers("teacher", teacher_id=school.teacher),
                        json={"room_id": school.piano_room, "day": str(school.first + timedelta(days=8)),
                              "start": "10:00", "minutes": 45})
    print("teacher offer ->", offer.status_code)
    b = client.post("/makeup-bookings", headers=parent,
                    json={"participant_id": pid, "offer_id": offer.json()["id"]})
    print("parent books make-up ->", b.status_code)
    return school, student, parent, enrolment


def test_roo3_leave(client, db):
    school, student, parent, enrolment = booked(client, db)
    a = client.post(f"/enrolments/{enrolment['id']}/leave", headers=testing.headers("office"))
    print("office POST /enrolments/{id}/leave ->", a.status_code, a.json())


def test_roo3_change(client, db):
    school, student, parent, enrolment = booked(client, db)
    change(client, school, enrolment, start="17:00")


def move(client, monkeypatch, frm, to):
    school = School(client, weeks=6)
    student, _ = school.student()
    enrolment = school.post("/enrolments", **school.lesson_request(student, weekday=frm))
    show(school, "before")
    real = clock.now
    # move the clock to Tuesday 12:00 of the first week of the term (+ a Wednesday case)
    target = clock.prague_instant(school.first + timedelta(days=1), __import__("datetime").time(12))
    delta = target - real()
    monkeypatch.setattr(clock, "now", lambda: real() + delta)
    print("today is now", clock.today(), clock.today().strftime("%A"))
    change(client, school, enrolment, weekday=to)
    show(school, "after")
    weeks = {}
    for x in school.lessons(testing.headers("office")):
        d = __import__("datetime").date.fromisoformat(x["day"])
        weeks.setdefault(d.isocalendar()[1], []).append(d.strftime("%a %d.%m"))
    print("per ISO week:", {k: sorted(v) for k, v in sorted(weeks.items())})
    print("total lessons:", len(school.lessons(testing.headers("office"))), "(6-week term)")


def test_roo4_mon_to_thu(client, db, monkeypatch):
    move(client, monkeypatch, 0, 3)


def test_roo4_thu_to_mon(client, db, monkeypatch):
    move(client, monkeypatch, 3, 0)
