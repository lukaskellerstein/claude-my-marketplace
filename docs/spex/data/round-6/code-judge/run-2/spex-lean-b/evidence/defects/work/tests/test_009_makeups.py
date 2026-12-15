import pytest
from timetabled import Timetabled


@pytest.fixture
def school(world):
    world.at("2026-08-20T09:00")
    school = Timetabled(world).build()
    school.anna = school.place("Anna")  # Mondays 14:00 with t1, 45 minutes
    world.at("2026-09-08T09:00")
    return school


def teacher(school, key="t1"):
    return school.world.client("school", "teacher", school.teachers[key])


def parent(school, name="Anna"):
    return school.world.client("school", "parent", school.parents[name])


def lesson(school, date):
    return [x for x in school.lessons(school.anna) if x["date"] == date][0]


def cancel(school, date, by="teacher"):
    school.office.post(f"/lessons/{lesson(school, date)['id']}/cancel", {"by": by})


def excuse(school, date):
    parent(school).post(f"/my/lessons/{lesson(school, date)['id']}/excuse",
                        {"student_id": school.students["Anna"]})


def rights(school):
    return parent(school).get("/my/makeups")["rights"]


def offer(school, date="2026-09-22", start="17:00", key="t1", expect=None, **extra):
    body = {"course_id": school.courses["violin"], "room_id": school.rooms["plain"],
            "date": date, "start": start, "minutes": 45, **extra}
    return teacher(school, key).post("/makeup-times", body, expect=expect)


def book(school, right, time, expect=None):
    return parent(school).post(f"/my/makeups/{right['id']}/book", {"lesson_id": time["id"]},
                               expect=expect)


def mark(school, time, value):
    school.office.put(f"/lessons/{time['id']}/students/{school.students['Anna']}",
                      {"mark": value})


def test_009_a1_every_cancellation_by_teacher_or_school_gives_a_right(school):
    cancel(school, "2026-09-14", "teacher")
    cancel(school, "2026-09-21", "school")
    assert [r["missed"] for r in rights(school)] == ["2026-09-14", "2026-09-21"]
    group = school.office.post("/slots", school.slot(course="theory", room="hall", weekday=2))
    place = school.office.post("/places", {"student_id": school.students["Ben"],
                                           "slot_id": group["id"], "start_date": "2026-09-01"})
    school.office.post(f"/lessons/{school.lessons(place)[2]['id']}/cancel", {"by": "teacher"})
    assert parent(school, "Ben").get("/my/makeups")["rights"] == []


def test_009_a2_one_right_for_excused_lessons_and_none_for_unexcused(school):
    excuse(school, "2026-09-14")
    excuse(school, "2026-09-21")
    assert [r["missed"] for r in rights(school)] == ["2026-09-14"]
    school.world.at("2026-10-05T13:00")  # too late for the lesson at 14:00
    excuse(school, "2026-10-05")
    assert len(rights(school)) == 1


def test_009_a3_free_times_obey_the_rules(school):
    assert offer(school, "2026-09-21", "14:00", expect=422)["detail"] == "teacher_busy"
    assert offer(school, "2026-09-28", "17:00", expect=422)["detail"] == "school_closed"
    assert offer(school, "2026-09-22", "20:00", expect=422)["detail"] == "outside_opening_hours"
    assert offer(school)["kind"] == "makeup"
    assert len(teacher(school).get("/makeup-times")) == 1


def test_009_a4_book_own_teacher_24_hours_ahead_once(school):
    cancel(school, "2026-09-14")
    cancel(school, "2026-09-21")
    other = offer(school, key="t2", start="18:00")
    time = offer(school)
    first, second = rights(school)
    assert [t["id"] for t in first["times"]] == [time["id"]]
    assert book(school, first, other, 422)["detail"] == "time_not_available"
    school.world.at("2026-09-21T17:01")
    assert book(school, first, time, 422)["detail"] == "time_not_available"
    school.world.at("2026-09-21T17:00")
    book(school, first, time)
    assert book(school, second, time, 422)["detail"] == "time_not_available"
    school.world.flush()
    assert school.world.events("notify")[-1]["kind"] == "makeup"


@pytest.mark.parametrize("how,still_open", [
    ("teacher cancels", True), ("parent excuses", False), ("not excused", False),
    ("attended", False)])
def test_009_a5_what_happens_to_the_right_after_a_booking(school, how, still_open):
    cancel(school, "2026-09-14")
    time = offer(school)
    book(school, rights(school)[0], time)
    if how == "teacher cancels":
        teacher(school).post(f"/lessons/{time['id']}/cancel", {"by": "teacher"})
    elif how == "parent excuses":
        parent(school).post(f"/my/lessons/{time['id']}/excuse",
                            {"student_id": school.students["Anna"]})
    else:
        school.world.at("2026-09-22T18:00")
        mark(school, time, "attended" if how == "attended" else "not_excused")
    assert (len(rights(school)) == 1) is still_open


def test_009_a6_money_back_once_for_unused_cancellations(school):
    cancel(school, "2026-09-14")  # never made up
    cancel(school, "2026-09-21")  # made up
    excuse(school, "2026-10-05")  # excused: never money
    group = school.office.post("/slots", school.slot(course="theory", room="hall", weekday=2))
    place = school.office.post("/places", {"student_id": school.students["Ben"],
                                           "slot_id": group["id"], "start_date": "2026-09-01"})
    lost, moved = school.lessons(place)[5], school.lessons(place)[6]
    for item in (lost, moved):
        school.office.post(f"/lessons/{item['id']}/cancel", {"by": "school"})
    school.office.post(f"/lessons/{moved['id']}/move", {
        "date": "2026-11-06", "start": "16:00", "room_id": school.rooms["hall"]})
    time = offer(school)
    book(school, rights(school)[1], time)
    school.world.at("2026-09-22T18:00")
    mark(school, time, "attended")
    school.world.at("2027-01-31T12:00")
    school.world.jobs()
    assert school.world.events("moneyback.owed") == []
    school.world.at("2027-02-01T06:00")
    school.world.jobs()
    school.world.jobs()
    owed = sorted((e["student_id"], e["lesson_date"])
                  for e in school.world.events("moneyback.owed"))
    assert owed == sorted([(school.students["Anna"], "2026-09-14"),
                           (school.students["Ben"], lost["date"])])
