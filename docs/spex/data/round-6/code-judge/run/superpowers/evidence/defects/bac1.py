from bac_common import *
from school_world import D, T, TUE, THU, World, at
from st_school import joining, models

sdb = db("school", models)
with sdb.session() as s:
    w = World(s)
    g1 = joining.create_group_slot(s, course_id=w.theory.id, term_id=w.t1.id, teacher_id=w.anna.id, room_id=w.hall.id, weekday=TUE, start=T(16)).id
    g2 = joining.create_group_slot(s, course_id=w.theory.id, term_id=w.t1.id, teacher_id=w.boris.id, room_id=w.garden.id, weekday=THU, start=T(16)).id
    a1 = w.apply(course=w.theory, child="Anicka", email="a@example.com").id
    a2 = w.apply(course=w.theory, child="Bara", email="b@example.com").id
at(D(2026, 8, 20))
c = office(sdb)


def lessons_for(name):
    rows = call(c, "GET", "/api/school/lessons?first=2026-09-01&last=2026-09-30")
    return [x for x in rows if name in str(x) and x.get("state") != "removed"]


def enrolment(name):
    with sdb.session() as s:
        e = s.scalar(select(models.Enrolment).join(models.Student).where(models.Student.name == name))
        return e.id, dict(status=e.status, slot=e.slot_id, total=e.total_lessons, billable=e.billable_lessons)


def accept(eid):
    with sdb.session() as s:
        joining.accept(s, eid)


call(c, "POST", f"/api/school/applications/{a1}/offer-group", json={"slot_id": g1})
e1, _ = enrolment("Anicka"); accept(e1)
print("old group lessons (Anicka, only student), September:", len(lessons_for("Anicka")))
call(c, "POST", f"/api/school/enrolments/{e1}/change", json={"from_date": "2026-09-01", "slot_id": g2})
print("old group still active, listed in GET /slots:", [x["id"] == g1 for x in call(c, "GET", f"/api/school/slots?term_id={w.t1.id}")])
call(c, "POST", f"/api/school/applications/{a2}/offer-group", json={"slot_id": g1})
e2, _ = enrolment("Bara"); accept(e2)
print("Bara enrolment:", enrolment("Bara")[1])
print("Bara lessons in the timetable, September:", len(lessons_for("Bara")))
with sdb.session() as s:
    from collections import Counter
    print("lessons of old slot by state:", Counter(s.scalars(select(models.Lesson.state).where(models.Lesson.slot_id == g1))))
    sent = [r.payload for r in s.scalars(select(events.Outbox).where(events.Outbox.type == "enrolment.saved").order_by(events.Outbox.id))]
    print("last enrolment.saved sent to billing:", {k: sent[-1][k] for k in ("student_name", "status", "billable_lessons", "total_lessons")})
