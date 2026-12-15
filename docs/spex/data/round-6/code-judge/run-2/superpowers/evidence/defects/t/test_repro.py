import sys; sys.path.insert(0, "/Users/lukaskellerstein/.cache/spex-bench/round-6/judge-2/superpowers/clean/backend/tests")
from school_world import D, T, TUE, World, at
from st_school import joining, lessons, models, people, calendar
from sqlalchemy import select

def fam(w, e): return w.s.get(models.Student, e.student_id).family_id

def test_s2_1(school):
    w = World(school); e = w.enrol(); parts = w.parts(e)
    at(D(2026, 8, 25))
    lesson = parts[1][1]; print("lesson date", lesson.date, lesson.kind)
    lessons.cancel(w.s, lesson.id, by="teacher")
    print("state after cancel:", lesson.state)
    year = w.s.get(models.Term, lesson.term_id).year_id
    calendar.add_day_off(w.s, year, lesson.date, lesson.date, "Surprise day off")
    w.s.flush(); w.s.refresh(lesson)
    print("state after day off:", lesson.state)
    p = parts[1][0]
    print("entitlement:", lessons.entitlement(w.s, p, lesson))
    at(D(2027, 2, 1)); lessons.run_refunds(w.s)
    print("refund.due events:", w.events("refund.due"))
    assert w.events("refund.due") == [], "refund emitted for a date that was a day off"

def test_s2_2(school):
    w = World(school); e = w.enrol(); fid = fam(w, e)
    people.mark_left(w.s, fid, D(2026, 9, 10))
    at(D(2027, 3, 1))
    # office adds a new application for the same family (office path: no family_id, no by_family)
    a = w.apply(email="jana@example.com", child="Eliska")
    print("application status:", a.status, " left_on:", w.s.get(models.Family, fid).left_on)
    at(D(2027, 9, 10)); people.erase_departed(w.s)
    print("family still there:", w.s.get(models.Family, fid) is not None, " apps:", w.s.query(models.Application).count())
    print("family.erased events:", w.events("family.erased"))
    assert w.s.get(models.Family, fid) is not None, "family with open application erased"
