"""Time POST /reenrolment with N active individual places (45 per teacher and room)."""
import sys, time, tracemalloc
from datetime import date
from repro import *
from sqlalchemy import event
from school import models as m, timetable

N = int(sys.argv[1])
s = school("2026-12-01T09:00")
rooms, teachers = [], []
for i in range((N + 44) // 45):
    rooms.append(s.office.post("/setup/rooms", {"building_id": s.buildings["main"], "name": f"r{i}",
                 "capacity": 4, "has_piano": False, "is_drum": False})["id"])
    teachers.append(s.teacher(f"x{i}"))
app = s.world.apps["school"]
with app.state.sessions.begin() as db:
    term = db.get(m.Term, s.term(1)["id"])
    days = {w: timetable.term_dates(db, term, w) for w in range(5)}
    for i in range(N):
        r, k = divmod(i, 45)
        fam = m.Family(name=f"F{i}", language="cs"); db.add(fam); db.flush()
        db.add(m.Parent(family_id=fam.id, name="p", email=f"p{i}@example.test", phone="+420"))
        st = m.Student(family_id=fam.id, first_name=f"S{i}", last_name="X", birth_date=date(2015, 1, 1))
        db.add(st); db.flush()
        slot = m.Slot(term_id=term.id, course_id=s.courses["violin"], teacher_id=teachers[r],
                      room_id=rooms[r], weekday=k % 5, start=13 * 60 + (k // 5) * 45, minutes=45,
                      first_date=term.start)
        db.add(slot); db.flush()
        place = m.Place(slot_id=slot.id, student_id=st.id, start_date=term.start, status="active")
        db.add(place); db.flush()
        for d in days[slot.weekday]:
            lesson = timetable.lesson_for(slot, d); db.add(lesson); db.flush()
            db.add(m.LessonStudent(lesson_id=lesson.id, student_id=st.id, place_id=place.id))
queries = [0]
event.listen(app.state.sessions.kw["bind"], "before_cursor_execute",
             lambda *a: queries.__setitem__(0, queries[0] + 1))
t = time.perf_counter()
s.office.post("/reenrolment", {"from_term_id": s.term(1)["id"], "term_id": s.term(2)["id"],
                               "deadline": "2027-01-15"})
took = time.perf_counter() - t
n_queries = queries[0]
answers = s.office.get("/reenrolment")[0]["answers"]
print(f"places={N} teachers/rooms={len(rooms)} POST /reenrolment: {took:.2f} s, {n_queries} SQL queries, "
      f"answers={len(answers)} conflicts={sum(a['answer'] == 'conflict' for a in answers)}")
