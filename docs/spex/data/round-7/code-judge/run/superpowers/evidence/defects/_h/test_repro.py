from school_world import D, T, THU, TUE, World, at
from st_school import joining, lessons, models, people, calendar, api_office
from st_common.errors import ApiError
from sqlalchemy import select
import pytest

def group_two(w):
    slot = joining.create_group_slot(w.s, w.theory.id, w.t1.id, w.anna.id, w.hall.id, THU, T(16))
    ens = []
    for i, n in enumerate(["A", "B"]):
        en = joining.offer_group(w.s, w.apply(email=f"{n}@x.com", child=n, course=w.theory).id, slot.id)
        joining.accept(w.s, en.id); ens.append(en)
    return ens

def test_S2_1(school):
    w = World(school)
    a, b = group_two(w)
    pa, lesson = w.parts(a)[0]; pb, l2 = w.parts(b)[0]
    assert lesson.id == l2.id
    at(D(2026, 9, 3), 18)
    lessons.mark(w.s, w.anna.id, pb.id, "attended", None)
    print("before:", lesson.state, pa.mark, pb.mark)
    lessons.mark(w.s, w.anna.id, pa.id, "teacher_cancelled", None)
    w.s.flush()
    print("after: lesson", lesson.state, lesson.cancelled_by, "A", pa.mark, "B", pb.mark)
    print("lesson.cancelled events:", len(w.events("lesson.cancelled")))
    assert pb.mark == "attended"

def test_S2_2(school):
    w = World(school)
    e = w.enrol()
    parts = w.parts(e)
    p, les = [x for x in parts if x[1].date == D(2026, 9, 15)][0]
    lessons.cancel(w.s, les.id, by="teacher")
    print("cancelled lesson", les.date, les.state)
    calendar.add_day_off(w.s, w.year.id, D(2026, 9, 14), D(2026, 9, 18), "late day off")
    w.s.flush()
    print("after day off: state", les.state, "refund events before run:", len(w.events("refund.due")))
    at(D(2027, 7, 5))
    lessons.run_refunds(w.s)
    dates = [x["date"] for x in w.events("refund.due")]
    print("refund.due dates:", dates, "-> refund emitted for a day-off date:", "2026-09-15" in [str(d) for d in dates])
    assert "2026-09-15" not in [str(d) for d in dates]

def test_S2_3(school):
    w = World(school)
    e = w.enrol()
    old_lessons = [x for _, x in w.parts(e) if x.date >= D(2026, 9, 29) and x.date <= D(2026,10,13)]
    old_ids = [x.id for x in old_lessons]
    joining.change_place(w.s, e.id, from_date=D(2026, 9, 29), teacher_id=w.anna.id, room_id=w.piano.id,
                         weekday=TUE, start=T(17))
    w.s.flush()
    print("after change_place old lessons:", [(x.date, x.start, x.state) for x in old_lessons])
    calendar.add_day_off(w.s, w.year.id, D(2026, 9, 28), D(2026, 10, 14), "x")
    off = w.s.scalar(select(models.DayOff).where(models.DayOff.name == "x"))
    calendar.remove_day_off(w.s, off.id)
    w.s.flush()
    print("after day off added+removed old-slot lessons:", [(x.date, x.start, x.state, len(lessons.participants(w.s, x.id))) for x in old_lessons])
    assert all(x.state == "removed" for x in old_lessons)

def test_S2_4(school):
    w = World(school)
    real = w.apply(email="victim@x.com", child="Real")
    fam_id = w.s.get(models.Student, real.student_id).family_id
    for i in range(9):
        w.apply(email="victim@x.com", child=f"Attacker{i}")
    n = w.s.scalar(select(__import__("sqlalchemy").func.count()).select_from(models.Student).where(models.Student.family_id == fam_id))
    print("students in victim family:", n)
    try:
        w.apply(email="victim@x.com", child="Second real child")
    except ApiError as e:
        print("real family gets:", e.code, e.status if hasattr(e,'status') else '')
        raise

def test_S2_8(school):
    w = World(school)
    e = w.enrol()
    fid = w.s.get(models.Student, e.student_id).family_id
    people.mark_left(w.s, fid, D(2026, 9, 10))
    at(D(2027, 10, 1))
    w.s.flush()
    app = joining.apply(w.s, parent_name="j", email="jana@example.com", phone="777", language="cs", child_name="Eliska",
                        birth_date=D(2017,5,1), course_id=w.piano_course.id, duration=45, preferred="Tue", experience="",
                        family_id=fid, by_family=False)
    w.s.flush()
    fam = w.s.get(models.Family, fid)
    print("open application", app.id, app.status, "left_on", fam.left_on)
    people.erase_departed(w.s); w.s.flush()
    print("family exists:", w.s.get(models.Family, fid) is not None, "application exists:", w.s.get(models.Application, app.id) is not None)
    assert w.s.get(models.Application, app.id) is not None
