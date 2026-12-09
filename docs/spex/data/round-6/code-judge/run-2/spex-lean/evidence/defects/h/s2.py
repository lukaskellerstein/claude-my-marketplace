import sys, tempfile, pathlib, time, datetime as dt
B="/Users/lukaskellerstein/.cache/spex-bench/round-6/judge-2/spex-lean/clean/backend"
sys.path[:0]=[B,B+"/tests"]
from world import World
from timetabled import Timetabled
from school.models import Student, Lesson, LessonStudent, Family
from sqlalchemy import select
def run(S,L):
    w=World(pathlib.Path(tempfile.mkdtemp())); w.at("2026-09-20T09:00"); s=Timetabled(w).build()
    p=s.place("Anna", start_date="2026-10-05")
    app=w.apps["school"]
    with app.state.sessions.begin() as ses:
        base=ses.scalars(select(Lesson)).first()
        fam=ses.scalars(select(Family)).first().id
        studs=[]
        for i in range(S):
            st=Student(family_id=fam,first_name=f"S{i}",last_name="Z",birth_date=dt.date(2015,1,1)); ses.add(st); studs.append(st)
        ls=[]
        for j in range(L):
            l=Lesson(slot_id=None,term_id=base.term_id,course_id=base.course_id,teacher_id=base.teacher_id,room_id=base.room_id,date=dt.date(2026,10,1)+dt.timedelta(days=j),start=600,minutes=30); ses.add(l); ls.append(l)
        ses.flush()
        for st in studs:
            for l in ls:
                ses.add(LessonStudent(lesson_id=l.id,student_id=st.id,note="n"))
        tid=base.teacher_id
    c=w.client("school","teacher",tid)
    t=time.perf_counter(); r=c.get("/my/students"); d=time.perf_counter()-t
    print(f"students={S} lessons={L} rows={S*L} returned={len(r)} time={d:.3f}s")
for S,L in [(10,10),(1000,10),(2000,10)]: run(S,L)
