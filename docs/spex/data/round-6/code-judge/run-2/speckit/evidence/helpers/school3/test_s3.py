from datetime import timedelta
from sqlalchemy import select
from app.db.models import Application, Lesson, Participant
from common import clock, testing
from tests.school import OFFICE, School
from tests.integration.test_joining import apply, confirm, listed, act


def test_s31_wait_keeps_trial(client, db):
    school = School(client)
    apply(client, school, "a@example.test")
    confirm(db)
    (app_,) = listed(client)
    body = {"teacher_id": school.teacher, "room_id": school.piano_room,
            "day": str(school.first), "start": "14:00"}
    r = act(client, app_["id"], "trial", body)
    print("after trial:", r["state"], r["trial"], "lessons:", [(x["kind"], x["day"], x["start"]) for x in school.lessons()])
    r = act(client, app_["id"], "wait")
    print("after wait:", r["state"], "trial:", r["trial"])
    print("lessons after wait:", [(x["kind"], x["day"], x["start"], x["state"]) for x in school.lessons()])
    with db.transaction() as s:
        a = s.scalars(select(Application)).one()
        print("trial_lesson_id still:", a.trial_lesson_id, "participants:", s.query(Participant).count())


def test_s35_cancel_past_marked(client, db, monkeypatch):
    school = School(client)
    student, family = school.student()
    school.post("/enrolments", **school.lesson_request(student))
    lesson = sorted(school.lessons(), key=lambda x: x["day"])[0]
    real = clock.now
    monkeypatch.setattr(clock, "now", lambda: real() + timedelta(days=14))
    pid = lesson["students"][0]["participant_id"]
    r = client.put(f"/lessons/{lesson['id']}/marks", json={"marks": [{"participant_id": pid, "mark": "attended"}]}, headers=testing.headers("office"))
    print("mark attended (lesson in the past) ->", r.status_code, r.json())
    r = client.post("/lessons/cancel", json={"lesson_ids": [lesson["id"]], "confirm": True}, headers=testing.headers("office"))
    print("school cancel of past held lesson ->", r.status_code, r.text[:200])
    with db.transaction() as s:
        l = s.get(Lesson, lesson["id"]); p = s.get(Participant, pid)
        print("lesson state:", l.state, "participant mark:", p.mark, "active:", p.active)
    print("outbox events:", [e.get("by") for e in testing.published(db, __import__("app.db.models", fromlist=["shared"]).shared, "lessons_cancelled")])


def test_s36_uncancel_clash(client, db, monkeypatch):
    school = School(client)
    student, family = school.student()
    school.post("/enrolments", **school.lesson_request(student))
    lesson = sorted(school.lessons(), key=lambda x: x["day"])[1]
    pid = lesson["students"][0]["participant_id"]
    teacher = testing.headers("teacher", teacher_id=school.teacher)
    r = client.put(f"/lessons/{lesson['id']}/marks", json={"marks": [{"participant_id": pid, "mark": "cancelled_teacher"}]}, headers=teacher)
    print("teacher cancels ->", r.status_code, r.json())
    # office books another lesson in same room/teacher/time
    s2, _ = school.student()
    body = {"teacher_id": school.teacher, "room_id": school.piano_room, "day": lesson["day"], "start": lesson["start"]}
    apply(client, school, "z@example.test"); confirm(db)
    (a,) = listed(client)
    r = client.post(f"/applications/{a['id']}/trial", json=body, headers=OFFICE)
    print("office books trial in the freed slot ->", r.status_code, r.text[:200])
    real = clock.now
    monkeypatch.setattr(clock, "now", lambda: real() + timedelta(days=30))
    teacher = testing.headers("teacher", teacher_id=school.teacher)
    r = client.put(f"/lessons/{lesson['id']}/marks", json={"marks": [{"participant_id": pid, "mark": "attended"}]}, headers=teacher)
    print("teacher re-marks old lesson attended ->", r.status_code, r.text[:200])
    same = [(x["kind"], x["day"], x["start"], x["state"], x["room"] if "room" in x else None) for x in school.lessons() if x["day"] == lesson["day"] and x["start"] == lesson["start"]]
    print("lessons at that slot:", same)


def test_s37_term(client, db):
    school = School(client)
    y = school.post("/years", label="2027/28")["id"]
    r = client.post("/terms", json={"school_year_id": y, "number": 1, "first_day": "2030-06-30", "last_day": "2030-01-01"}, headers=OFFICE)
    print("POST /terms first 2030-06-30 last 2030-01-01 ->", r.status_code, r.text)


def test_s38_hours(client, db):
    school = School(client)
    b = school.post("/buildings", name="Nová")["id"]
    school.room(b, "N1")
    r = client.post("/opening-hours", json={"building_id": b, "weekday": 0, "opens": "18:00", "closes": "08:00"}, headers=OFFICE)
    print("POST /opening-hours opens 18:00 closes 08:00 ->", r.status_code, r.text)
    rep = client.get(f"/reports/rooms?week={school.first}", headers=OFFICE).json()
    print("reports/rooms:", [x for x in rep if x["building"] == "Nová"])
