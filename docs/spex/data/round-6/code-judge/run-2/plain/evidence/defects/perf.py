import sys, time
B="/Users/lukaskellerstein/.cache/spex-bench/round-6/judge-2/plain/clean/backend"
for p in ["tests","common","identity","school","billing","messages"]: sys.path.insert(0,f"{B}/{p}")
sys.dont_write_bytecode=True
from datetime import date, datetime, timezone
import pytest
from sqlalchemy import event
from school import School, OFFICE
from school_app.models import Family, Child, Application, Slot, GroupCourse

def measure(s, path):
    eng = s.w.factories["school"][0].kw["bind"]
    n=[0]
    def cnt(*a): n[0]+=1
    event.listen(eng,"before_cursor_execute",cnt)
    s.w.use("school").close()
    t=time.perf_counter(); s.w.call(OFFICE,"GET","school",path); dt=time.perf_counter()-t
    event.remove(eng,"before_cursor_execute",cnt)
    return n[0], dt

def fill(s, kind, N):
    with s.w.use("school") as db:
        if kind=="apps":
            db.add_all([Application(parent_name="P",email=f"p{i}@x.cz",first_name="A",last_name="B",birth_date=date(2016,1,1),instrument="piano",duration=30,status="new") for i in range(N)])
        elif kind=="families":
            for i in range(N):
                db.add(Family(id=f"f{i}",email=f"p{i}@x.cz",parent_name=f"P{i}")); 
            db.flush()
            db.add_all([Child(family_id=f"f{i}",first_name="A",last_name="B",birth_date=date(2016,1,1)) for i in range(N)])
        elif kind=="slots":
            gc=GroupCourse(name_cs="T",name_en="T",kind="theory",duration=45,capacity=10,age_min=6,age_max=9); db.add(gc); db.flush()
            from school_app.models import Teacher, Room
            tid=db.query(Teacher).first().id; rid=db.query(Room).first().id
            db.add_all([Slot(term_id=s.term1,teacher_id=tid,room_id=rid,weekday=i%5,start_min=800+i,duration=45,group_course_id=gc.id,start_date=date(2026,9,1)) for i in range(N)])
        db.commit()

@pytest.mark.parametrize("kind,path",[("apps","/office/applications"),("families","/office/families"),("slots",None)])
def test_perf(tmp_path_factory, monkeypatch, kind, path):
    for N in (10,1000):
        s=School(tmp_path_factory.mktemp("w"), monkeypatch)
        fill(s,kind,N)
        p = path or f"/office/timetable?term_id={s.term1}"
        q,dt=measure(s,p)
        print(f"RESULT {kind} rows={N} queries={q} seconds={dt:.3f}")
