import time, pytest
from sqlalchemy import event
from timetabled import Timetabled

def mk(world, n):
    world.at("2026-08-20T09:00")
    s = Timetabled(world).build()
    s.teacher("t3"); s.teacher("t4")
    s.names = []
    rooms = ["plain", "piano", "drums", "hall"]; teachers = ["t1", "t2", "t3", "t4"]
    for i in range(n):
        name = f"S{i}"
        fam = s.office.post("/families", {"name": name, "parents": [{"name": "P", "email": f"{name}@e.test", "phone": "+420123"}],
              "students": [{"first_name": name, "last_name": "X", "birth_date": "2016-03-01"}]})
        s.students[name] = fam["students"][0]["id"]; s.families[name] = fam["id"]; s.parents[name] = fam["parents"][0]["id"]
        g = i // 40; j = i % 40
        wd, k = divmod(j, 8)
        h = 13 * 60 + 45 * k
        s.place(name, weekday=wd, start=f"{h//60:02d}:{h%60:02d}", teacher=teachers[g], room=rooms[g])
        s.names.append(name)
    world.flush()
    return s

def counter(world):
    box = {"n": 0}
    for app in world.apps.values():
        eng = app.state.sessions.kw["bind"]
        event.listen(eng, "before_cursor_execute", lambda *a: box.__setitem__("n", box["n"] + 1))
    return box

@pytest.mark.parametrize("n", [20, 80, 160])
def test_s31_reenrol(world, n):
    s = mk(world, n)
    world.at("2027-01-04T09:00")
    box = counter(world)
    t = time.time()
    s.office.post("/reenrolment", {"from_term_id": s.term(1)["id"], "term_id": s.term(2)["id"], "deadline": "2027-01-15"})
    print(f"\nS3-1 N={n} reenrolment round: {time.time()-t:.2f}s, {box['n']} queries")

def test_s32_past_clash(world):
    world.at("2026-08-20T09:00")
    s = Timetabled(world).build()
    # Anna had a weekly Monday 14:00 theory group lesson in September, ended 2026-09-30 (stored lessons still planned)
    p = s.place("Anna", start_date="2026-09-01", weekday=0, start="14:00", teacher="t1", room="plain")
    # her individual place ended on 2026-09-30
    s.office.post(f"/places/{p['id']}/end", {"end_date": "2026-10-01"})
    print("place", p)
    r = s.office.get(f"/places/{p['id']}/lessons")
    print(len(r), "lessons; first", r[0]["date"], r[0]["status"], "last", r[-1]["date"])
    world.at("2026-11-03T09:00")
    # now a group lesson Monday 14:00, student joins mid-term 2026-11-03
    resp = s.office.post("/places", {"student_id": s.students["Anna"], "start_date": "2026-11-03",
        "slot": s.slot(course="theory", weekday=0, start="14:00", room="piano", teacher="t2", minutes=45)}, expect=422)
    print("response:", resp)

@pytest.mark.parametrize("n", [10, 40])
def test_s33_my_students(world, n):
    s = mk(world, n)
    world.at("2026-09-10T09:00")
    t1 = world.client("school", "teacher", s.teachers["t1"])
    box = counter(world)
    t = time.time()
    r = t1.get("/my/students")
    dt = time.time() - t
    print(f"\nS3-3 students={n} lesson rows={n*22}~ /my/students: {dt:.3f}s, {box['n']} queries, {len(r)} students")

@pytest.mark.parametrize("n", [20, 160])
def test_s34_lessons(world, n):
    s = mk(world, n)
    world.at("2026-09-10T09:00")
    box = counter(world)
    t = time.time()
    r = s.office.get("/timetable?week_of=2026-09-07")
    print(f"\nS3-4 school={n} students: /timetable week: {time.time()-t:.3f}s, {box['n']} queries, {len(r)} lessons")
    box["n"] = 0
    t = time.time()
    r = world.client("school", "teacher", s.teachers["t1"]).get("/my/lessons?since=2026-09-01&until=2026-10-15")
    print(f"S3-4 school={n}: teacher t1 /my/lessons 6 weeks: {time.time()-t:.3f}s, {box['n']} queries, {len(r)} lessons")
