"""Reproduces BAC-1..8 through the school service's HTTP API against a throwaway PostgreSQL."""
import sys
from sqlalchemy import select
from fastapi.testclient import TestClient
from school_world import D, T, THU, TUE, World, at
from st_common import clock
from st_common.db import Database
from st_school import joining, lessons, main, models, people

URL = "postgresql+psycopg://postgres:test@127.0.0.1:55497/postgres"
db = Database.fresh(URL, models.Base)
app = main.create(db)
OFFICE = TestClient(app, headers={"x-user-id": "o", "x-role": "office"})
PUBLIC = TestClient(app)


def teacher(t):
    return TestClient(app, headers={"x-user-id": t, "x-role": "teacher"})


def say(c, method, path, **kw):
    r = c.request(method, path, **kw)
    print(f"{method} {path} {kw.get('json', '')}\n  -> {r.status_code} {r.text[:700]}")
    return r


OPEN_SESSIONS = []


def world():
    for old in OPEN_SESSIONS:
        old.close()
    Database.fresh(URL, models.Base)
    s = db.maker()
    w = World(s)
    OPEN_SESSIONS.append(s)
    return w, s


def now():
    print("clock:", clock.now())


def lessons_of(s, *where):
    s.expire_all()
    return list(s.scalars(select(models.Lesson).where(*where).order_by(models.Lesson.date, models.Lesson.start)))


def bac1():
    w, s = world()
    e = w.enrol()
    s.commit()
    at(D(2027, 3, 1)); now()
    print("term 1 ends", w.t1.ends)
    with db.session() as x:
        joining.lapse_unconfirmed(x); lessons.run_refunds(x); people.erase_departed(x)
    s.expire_all()
    print("enrolment status", s.get(models.Enrolment, e.id).status, "ends", s.get(models.Enrolment, e.id).ends)
    say(teacher(w.anna.id), "GET", "/api/school/teacher/students")


def bac2():
    w, s = world()
    e = w.enrol()
    fid = s.get(models.Student, e.student_id).family_id
    course = w.piano_course.id
    s.commit()
    at(D(2026, 9, 10)); now()
    say(OFFICE, "POST", f"/api/school/families/{fid}/left", json={"left_on": "2026-09-10"})
    at(D(2027, 8, 10)); now()
    say(PUBLIC, "POST", "/api/school/public/applications", json={
        "parent_name": "jana", "email": "jana@example.com", "phone": "777", "language": "cs",
        "child_name": "Eliska", "birth_date": "2017-05-01", "course_id": course, "duration": 45,
        "preferred": "", "experience": ""})
    say(OFFICE, "GET", "/api/school/applications")
    at(D(2027, 9, 10)); now()
    s.expire_all()
    print("left_on", s.get(models.Family, fid).left_on)
    print("running erase_departed (the hourly job)")
    with db.session() as x:
        people.erase_departed(x)
    say(OFFICE, "GET", "/api/school/applications")
    say(OFFICE, "GET", f"/api/school/families/{fid}")


def bac3():
    for kind in ("group", "individual"):
        print(f"--- {kind} lesson")
        w, s = world()
        if kind == "group":
            slot = joining.create_group_slot(s, w.theory.id, w.t1.id, w.anna.id, w.garden.id, TUE, T(15))
            es = []
            for mail, child in (("a@x.cz", "Ala"), ("b@x.cz", "Bara")):
                a = w.apply(email=mail, child=child, course=w.theory)
                e = joining.offer_group(s, a.id, slot.id); joining.accept(s, e.id); es.append(e)
        else:
            es = [w.enrol()]
        p, lesson = w.parts(es[0])[0]
        fid = s.get(models.Student, es[0].student_id).family_id
        s.commit()
        at(D(2026, 9, 1), 9); now()
        parent = TestClient(app, headers={"x-user-id": "p", "x-role": "parent", "x-family-id": fid})
        say(parent, "POST", f"/api/school/me/lessons/{p.id}/excuse")
        n = len(w.events("lesson.cancelled"))
        say(OFFICE, "POST", f"/api/school/teachers/{w.anna.id}/cancel-days",
            json={"first": "2026-09-01", "last": "2026-09-01"})
        s.expire_all()
        x = s.get(models.Lesson, lesson.id)
        print("lesson", x.date, x.start, "state", x.state, "| marks",
              [q.mark for q in lessons.participants(s, x.id)], "| lesson.cancelled notices sent:",
              len(w.events("lesson.cancelled")) - n, "| pay_state now:", lessons.pay_state(s, x))
        if kind == "group":
            s.commit()
            other = [q for q in lessons.participants(s, x.id) if q.id != p.id][0]
            at(D(2026, 9, 1), 17); now()
            print("pay_state after the hour, nobody could mark (teacher ill):", lessons.pay_state(s, x))
        else:
            ent = lessons.entitlements(s, fid)
            print("make-up entitlements of the family:", [(l.date, why) for _, l, why in ent])


def bac4():
    w, s = world()
    a_slot = joining.create_group_slot(s, w.theory.id, w.t1.id, w.anna.id, w.garden.id, TUE, T(15))
    b_slot = joining.create_group_slot(s, w.theory.id, w.t1.id, w.boris.id, w.hall.id, THU, T(15))
    app1 = w.apply(email="a@x.cz", child="Ala", course=w.theory)
    e = joining.offer_group(s, app1.id, a_slot.id); joining.accept(s, e.id)
    app2 = w.apply(email="b@x.cz", child="Bara", course=w.theory)
    s.commit()
    say(OFFICE, "POST", f"/api/school/enrolments/{e.id}/change", json={"from_date": "2026-09-01", "slot_id": b_slot.id})
    r = OFFICE.get(f"/api/school/slots?term_id={w.t1.id}")
    print("active slots:", [(x["id"] == a_slot.id and "A" or "B", x["active"], len(x["students"])) for x in r.json()])
    say(OFFICE, "POST", f"/api/school/applications/{app2.id}/offer-group", json={"slot_id": a_slot.id})
    s.expire_all()
    new = s.scalar(select(models.Enrolment).where(models.Enrolment.id != e.id))
    joining.accept(s, new.id); s.commit()
    rows = lessons_of(s, models.Lesson.slot_id == a_slot.id)
    print("slot A lesson states:", {st: sum(x.state == st for x in rows) for st in {x.state for x in rows}})
    print("new enrolment status", new.status, "total", new.total_lessons, "billable", new.billable_lessons,
          "| lessons the child actually has:", len(lessons.participants_of(s, new.id)))
    r = OFFICE.get("/api/school/lessons?first=2026-09-01&last=2026-09-30").json()
    print("Anna's (slot A) lessons on September timetable:", len([x for x in r if x["slot_id"] == a_slot.id]))


def bac5():
    for label in ("same weekday and time (room change)", "different time"):
        print("---", label)
        w, s = world()
        e = w.enrol()
        year = w.year.id
        s.commit()
        say(OFFICE, "POST", f"/api/school/enrolments/{e.id}/change", json={
            "from_date": "2026-09-15", "teacher_id": w.anna.id, "room_id": w.garden.id if False else w.hall.id,
            "weekday": TUE, "start": "15:00" if label.startswith("same") else "17:00"})
        r = say(OFFICE, "POST", f"/api/school/years/{year}/daysoff",
                json={"name": "x", "starts": "2026-09-22", "ends": "2026-09-22"})
        say(OFFICE, "DELETE", f"/api/school/daysoff/{r.json()['id']}")
        r = OFFICE.get("/api/school/lessons?first=2026-09-22&last=2026-09-22").json()
        print("timetable 22 Sep:", [(x["start"], x["room_name"], x["state"], [p["name"] for p in x["participants"]]) for x in r])


def bac6():
    w, s = world()
    a = w.apply()
    s.commit()
    at(D(2026, 9, 8), 18); now()
    say(OFFICE, "POST", f"/api/school/applications/{a.id}/offer-individual", json={
        "term_id": w.t1.id, "teacher_id": w.anna.id, "room_id": w.piano.id, "weekday": TUE, "start": "14:00"})
    s.expire_all()
    e = s.scalar(select(models.Enrolment))
    joining.accept(s, e.id); s.commit()
    p, x = lessons.participants_of(s, e.id)[0]
    print("accepted at", clock.now(), "| starts", e.starts, "billable_lessons", e.billable_lessons, "total", e.total_lessons)
    print("first lesson:", x.date, x.start, x.state, "started:", lessons.started(x))
    print("enrolment.saved sent to billing:", w.events("enrolment.saved")[-1])


def bac7():
    w, s = world()
    e = w.enrol()
    s.commit()
    at(D(2026, 10, 7)); now()
    say(OFFICE, "POST", f"/api/school/enrolments/{e.id}/end", json={"last_day": "2026-10-07"})
    say(OFFICE, "GET", f"/api/school/slots?term_id={w.t1.id}")
    r = OFFICE.get(f"/api/school/stats?term_id={w.t1.id}").json()
    print("stats rooms:", [x for x in r["rooms"] if x["name"] == "P1"])


def bac8():
    w, s = world()
    a = w.apply()
    s.commit()
    say(OFFICE, "POST", f"/api/school/applications/{a.id}/trial", json={
        "teacher_id": w.anna.id, "room_id": w.piano.id, "date": "2026-09-08", "start": "15:00"})
    say(OFFICE, "POST", f"/api/school/applications/{a.id}/withdraw")
    at(D(2026, 9, 7)); now()
    r = teacher(w.anna.id).get("/api/school/teacher/lessons?first=2026-09-08&last=2026-09-08").json()
    print("teacher timetable 8 Sep:", [(x["kind"], x["start"], x["state"], [p["name"] for p in x["participants"]]) for x in r])
    say(teacher(w.anna.id), "GET", "/api/school/teacher/students")
    b = w.apply(email="b@x.cz", child="Bara")
    s.commit()
    say(OFFICE, "POST", f"/api/school/applications/{b.id}/trial", json={
        "teacher_id": w.anna.id, "room_id": w.piano.id, "date": "2026-09-08", "start": "15:00"})


for n in sys.argv[1:]:
    globals()[f"bac{n}"]()
