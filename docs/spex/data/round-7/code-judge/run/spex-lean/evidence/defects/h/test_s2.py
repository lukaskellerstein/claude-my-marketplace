import time, datetime as dt, pytest
from timetabled import Timetabled
from school.models import Student, Lesson, LessonStudent, Family

@pytest.mark.parametrize("n", [100, 10000])
def test_s2(world, n):
    world.at("2026-09-15T09:00")
    school = Timetabled(world).build()
    teacher = school.teachers["t1"]
    term = school.term()["id"]
    fam = school.families["Anna"]
    with world.apps["school"].state.sessions.begin() as s:
        lesson = Lesson(slot_id=None, term_id=term, course_id=school.courses["violin"], teacher_id=teacher,
                        room_id=school.rooms["plain"], date=dt.date(2026, 9, 14), start=840, minutes=45)
        s.add(lesson); s.flush()
        for i in range(n):
            st = Student(family_id=fam, first_name=f"S{i}", last_name="Z", birth_date=dt.date(2016, 1, 1))
            s.add(st); s.flush()
            s.add(LessonStudent(lesson_id=lesson.id, student_id=st.id, note=f"note {i}"))
    t = school.world.client("school", "teacher", teacher)
    t0 = time.time(); r = t.get("/my/students"); dt_ = time.time() - t0
    print(f"\nRESULT students={n} rows={n} GET /my/students returned {len(r)} in {dt_:.2f}s")
