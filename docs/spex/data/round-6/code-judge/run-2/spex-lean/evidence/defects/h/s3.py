import sys, tempfile, pathlib, time, datetime as dt
B="/Users/lukaskellerstein/.cache/spex-bench/round-6/judge-2/spex-lean/clean/backend"
sys.path[:0]=[B,B+"/tests"]
from world import World
from timetabled import Timetabled
from school.models import Lesson
from sqlalchemy import select, event
def run(M):
    w=World(pathlib.Path(tempfile.mkdtemp())); w.at("2026-09-20T09:00"); s=Timetabled(w).build()
    s.place("Anna", start_date="2026-10-05")
    app=w.apps["school"]
    with app.state.sessions.begin() as ses:
        b=ses.scalars(select(Lesson)).first()
        days=[b.date+dt.timedelta(days=7*k) for k in range(15)]
        for j in range(M):  # other lessons of the school on the same term dates, at evening hours (no overlap with new slot)
            ses.add(Lesson(slot_id=None,term_id=b.term_id,course_id=b.course_id,teacher_id="other",room_id=b.room_id,date=days[j%15],start=1100+(j%10),minutes=1,kind="regular",status="planned"))
    engine=app.state.sessions.kw["bind"]; n=[0]
    event.listen(engine,"before_cursor_execute",lambda *a: n.__setitem__(0,n[0]+1))
    t=time.perf_counter(); s.place("Ben", start_date="2026-10-05", start="16:00", weekday=b.date.weekday()); d=time.perf_counter()-t
    print(f"planned lessons in school={M} one new weekly time: {d:.3f}s sql statements={n[0]}")
for M in (100,1000,10000): run(M)
