import time, pytest
from sqlalchemy import event, select
from school_world import D, T, THU, TUE, World, at
from st_school import joining, lessons, models, api_teacher, api_office
import st_school.api_office as ao

def counted(s, fn):
    s.flush(); s.commit(); s.expunge_all()
    n = [0]
    def cb(*a, **k): n[0] += 1
    event.listen(s.get_bind(), "before_cursor_execute", cb)
    t = time.perf_counter()
    r = fn()
    dt = time.perf_counter() - t
    event.remove(s.get_bind(), "before_cursor_execute", cb)
    return n[0], dt, r

def build(w, n):
    # n individual students, each on a own slot so no clashes: use both teachers/rooms and varied times
    rooms = [w.piano, w.garden]
    k = 0
    for i in range(n):
        start = T(9 + (i // 2) % 10, (i % 2) * 0)
        teacher = w.anna if i % 2 == 0 else w.boris
        room = rooms[i % 2]
        w.enrol(email=f"f{i}@x.com", child=f"C{i}", start=start, teacher=teacher, room=room, weekday=TUE) if False else None
    return

@pytest.mark.parametrize("n", [3, 30])
def test_S2_5(school, n):
    w = World(school)
    from st_school.models import Lesson
    for i in range(n):
        w.enrol(email=f"f{i}@x.com", child=f"C{i}", start=T(9 + i // 2 % 10, 0), teacher=w.anna if i%2==0 else w.boris, weekday=[TUE,TUE,2,2,3,3,0,0,1,1][i//2%10] if False else TUE, term=w.t1) if False else None
    # simpler: enrol into distinct weekday/start combos
    combos = [(wd, T(h)) for wd in (0, 1, 2, 3, 4) for h in range(9, 19, 1)]
    for i in range(n):
        wd, st = combos[i % len(combos)]
        w.enrol(email=f"f{i}@x.com", child=f"C{i}", weekday=wd, start=st, teacher=w.anna if i < len(combos) else w.boris,
                room=w.piano if i < len(combos) else w.garden)
    nl = w.s.query(models.Lesson).count()
    q, dt, out = counted(w.s, lambda: api_teacher.lessons_between(w.s, D(2026, 9, 1), D(2026, 10, 31)))
    print(f"S2-5 students={n} lessons_in_db={nl} lessons_returned={len(out)} queries={q} seconds={dt:.3f} queries_per_lesson={q/len(out):.1f}")

@pytest.mark.parametrize("n", [10, 100])
def test_S2_6(school, n):
    w = World(school)
    for i in range(n):
        w.apply(email=f"f{i}@x.com", child=f"C{i}")
    q, dt, out = counted(w.s, lambda: ao.applications(w.s))
    print(f"S2-6 applications={n} returned={len(out)} queries={q} seconds={dt:.3f} queries_per_app={q/len(out):.1f}")

@pytest.mark.parametrize("n", [3, 30])
def test_S2_7(school, n):
    w = World(school)
    combos = [(wd, T(h)) for wd in (0, 1, 2, 3, 4) for h in range(9, 19, 1)]
    for i in range(n):
        wd, st = combos[i % len(combos)]
        w.enrol(email=f"f{i}@x.com", child=f"C{i}", weekday=wd, start=st, teacher=w.anna if i < len(combos) else w.boris,
                room=w.piano if i < len(combos) else w.garden)
    at(D(2027, 7, 5))
    nparts = w.s.query(models.Participant).count()
    q, dt, _ = counted(w.s, lambda: lessons.run_refunds(w.s))
    print(f"S2-7 students={n} participants={nparts} queries={q} seconds={dt:.3f} (no refund owed)")
