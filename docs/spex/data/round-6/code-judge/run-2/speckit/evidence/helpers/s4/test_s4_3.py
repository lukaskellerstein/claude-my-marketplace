import os, time
from datetime import timedelta
import pytest
from common import clock
from tests.school import OFFICE, School, monday

SIZES = [int(x) for x in os.environ.get("SIZES", "11,77").split(",")]

@pytest.mark.parametrize("n", SIZES)
def test_open_confirmation(client, db, n):
    school = School(client, first=monday(4), weeks=6)
    nxt = school.post("/terms", school_year_id=school.year, number=2, first_day=str(monday(12)), last_day=str(monday(18) - timedelta(days=1)))["id"]
    # one individual lesson per (weekday, hour) slot, same teacher and room
    slots = [(w, f"{h:02d}:00") for w in range(7) for h in range(8, 19)]
    for i in range(n):
        student, _ = school.student()
        w, start = slots[i % len(slots)]
        teacher = school.teacher if i < len(slots) else school.teacher_b
        room = school.piano_room if i < len(slots) else school.other_piano
        school.post("/enrolments", **school.lesson_request(student, start, weekday=w, teacher_id=teacher, room_id=room))
    t = time.perf_counter()
    r = client.post(f"/terms/{nxt}/confirmation", json={"confirm_by": str(clock.today() + timedelta(days=10))}, headers=OFFICE)
    dt = time.perf_counter() - t
    print(f"RESULT enrolments={n} status={r.status_code} offered={r.json().get('offered')} open_confirmation_seconds={dt:.3f}")
