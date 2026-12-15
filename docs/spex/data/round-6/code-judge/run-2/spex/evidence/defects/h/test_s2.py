import sys
sys.path.insert(0, "/Users/lukaskellerstein/.cache/spex-bench/round-6/judge-2/spex/clean/backend/tests")
from conftest import *  # noqa
from test_013_teachers_pay import *  # noqa
from test_008_attendance import marks_in

def test_s2(school):
    violin = school.solo()
    school.now_is("2030-09-03T09:00")   # lesson of Monday 2030-09-02 is over
    lesson = school.lesson_on(violin, "2030-09-02")
    t = school.teaching()
    assert mark(t, lesson, (school.anna, "attended", "")).status_code == 200
    print("BEFORE marks:", marks_in(t, lesson), "status:", school.lesson_on(violin, "2030-09-02")["status"])
    days = {"teacher_id": school.teacher, "first": "2030-09-02", "last": "2030-09-03"}
    r = school.api.post("/api/school/cancellations", json=days)
    print("cancel range incl. yesterday:", r.status_code, r.json())
    print("AFTER marks:", marks_in(t, lesson), "status:", school.lesson_on(violin, "2030-09-02")["status"])
    school.world.deliver("messages", source="school")
