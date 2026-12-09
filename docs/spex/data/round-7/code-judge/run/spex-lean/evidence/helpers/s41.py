import sys, time
sys.path.insert(0, "/Users/lukaskellerstein/.cache/spex-bench/round-7/judge/spex-lean/clean/backend")
from datetime import date
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session
from school.models import *
from school.views import lessons_out

def run(n, distinct):
    e = create_engine("sqlite://")
    Base.metadata.create_all(e)
    with Session(e) as s:
        b = Building(id="b", name="B"); s.add(b)
        s.add(Student(id="st", family_id="f", first_name="A", last_name="B", birth_date=date(2015,1,1)))
        for i in range(n if distinct else 1):
            s.add_all([Room(id=f"r{i}", building_id="b", name="R", capacity=1), Course(id=f"c{i}", kind="individual", name_cs="c", name_en="c", price_group="g"), Teacher(id=f"t{i}", name="T", email="e")])
        for i in range(n):
            k = i if distinct else 0
            s.add(Lesson(id=f"l{i}", term_id="t", course_id=f"c{k}", teacher_id=f"t{k}", room_id=f"r{k}", date=date(2026,9,1), start=840, minutes=45))
            s.add(LessonStudent(id=f"ls{i}", lesson_id=f"l{i}", student_id="st"))
        s.commit(); s.expunge_all()
        ls = s.query(Lesson).all(); s.expunge_all()
        # fresh session so identity map is empty
    with Session(e) as s:
        ls = s.query(Lesson).all()
        cnt = [0]
        event.listen(e, "before_cursor_execute", lambda *a: cnt.__setitem__(0, cnt[0]+1))
        t = time.perf_counter(); lessons_out(s, ls); dt = time.perf_counter()-t
        print(f"lessons={n} distinct_refs={distinct} queries={cnt[0]} time={dt:.4f}s")
for d in (False, True):
    for n in (10, 1000):
        run(n, d)
