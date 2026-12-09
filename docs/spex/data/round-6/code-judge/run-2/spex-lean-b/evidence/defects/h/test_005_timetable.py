import pytest
from timetabled import Timetabled

from identity import sample as identity_sample
from school import sample as school_sample
from school import timetable


@pytest.fixture
def school(world):
    world.at("2026-08-20T09:00")
    return Timetabled(world).build()


def test_005_a1_office_gives_a_place(school):
    place = school.place()
    assert place["status"] == "active" and place["start_date"] == "2026-09-01"
    slots = school.office.get(f"/slots?term_id={school.term()['id']}")
    assert slots[0]["start"] == "14:00" and slots[0]["places"][0]["student"] == "Anna X"
    school.world.flush()
    event = school.world.events("place.saved")[-1]
    assert event["total_lessons"] == event["lessons"] > 15


def test_005_a2_no_double_booking(school):
    school.place()
    assert school.refused("Ben", teacher="t1", room="piano") == "teacher_busy"
    assert school.refused("Ben", teacher="t2") == "room_busy"
    assert school.refused("Anna", teacher="t2", room="piano") == "student_busy"
    school.place("Ben", teacher="t1", start="14:45")  # right after is fine


def test_005_a3_unfit_rooms_group_limits_and_ages(school):
    assert school.refused(course="drums", room="plain") == "needs_drum_room"
    assert school.refused(course="piano", room="plain") == "needs_piano"
    group = school.office.post("/slots", school.slot(course="theory", room="hall", weekday=2))
    join = lambda name, code=None: school.office.post(  # noqa: E731
        "/places", {"student_id": school.students[name], "slot_id": group["id"]},
        expect=code)
    join("Anna")
    join("Ben")
    assert join("Cyril", 422)["detail"] == "group_full"  # the limit is 2
    other = school.office.post("/slots", school.slot(course="theory", room="hall", weekday=3))
    adult = {"student_id": school.students["Dan"], "slot_id": other["id"]}
    assert school.office.post("/places", adult, expect=422)["detail"] == "age_out_of_range"


def test_005_a4_teacher_hours_opening_hours_and_travel(school):
    assert school.refused(start="12:30") == "outside_opening_hours"
    school.office.put(f"/teachers/{school.teachers['t1']}/hours", [
        {"building_id": school.buildings[b], "weekday": 0, "start": "14:00", "end": "19:00"}
        for b in ("main", "garden")])
    assert school.refused(start="13:00") == "outside_teacher_hours"
    school.place(start="14:00", minutes=45)
    assert school.refused("Ben", room="garden1", start="15:14") == "travel_time"
    school.place("Ben", room="garden1", start="15:15")


def test_005_a5_every_lesson_without_closed_days_and_late_start(school):
    full = school.place(weekday=2)  # Wednesdays
    days = [x["date"] for x in school.lessons(full)]
    assert days[0] == "2026-09-02" and days[-1] == "2027-01-27"
    assert "2026-10-28" not in days and "2026-12-23" in days  # holiday; no break entered yet
    late = school.place("Ben", start_date="2027-01-05", weekday=2, start="16:00")
    assert [x["date"] for x in school.lessons(late)] == [
        "2027-01-06", "2027-01-13", "2027-01-20", "2027-01-27"]
    school.office.post(f"/setup/years/{school.year['id']}/closures",
                       {"name": "Vánoce", "start": "2026-12-23", "end": "2027-01-06"})
    assert "2026-12-23" not in [x["date"] for x in school.lessons(full)]
    assert len(school.lessons(late)) == 3
    school.world.flush()
    last = [e for e in school.world.events("place.saved") if e["id"] == late["id"]][-1]
    assert last["lessons"] == 3 and last["total_lessons"] == len(school.lessons(full))


def test_005_a6_week_by_teacher_and_room(school):
    school.place()
    school.place("Ben", teacher="t2", room="piano")
    week = "/timetable?week_of=2026-09-09"
    assert len(school.office.get(week)) == 2
    assert [x["students"][0]["name"] for x in school.office.get(
        f"{week}&teacher_id={school.teachers['t2']}")] == ["Ben X"]
    assert len(school.office.get(f"{week}&room_id={school.rooms['plain']}")) == 1


def test_005_a7_teachers_and_parents_see_their_own(school):
    school.place()
    school.place("Ben", teacher="t2", room="piano")
    span = "/my/lessons?since=2026-09-01&until=2026-09-13"
    teacher = school.world.client("school", "teacher", school.teachers["t1"])
    assert {x["students"][0]["name"] for x in teacher.get(span)} == {"Anna X"}
    parent = school.world.client("school", "parent", school.parents["Ben"])
    assert {x["students"][0]["name"] for x in parent.get(span)} == {"Ben X"}


def test_005_a8_sample_timetable_breaks_no_rule(world):
    identity_sample.load(world.apps["identity"].state.sessions, "sample password 1")
    sessions = world.apps["school"].state.sessions
    school_sample.load(sessions)
    from sqlalchemy import select

    from school.models import Lesson, LessonStudent, Place, Slot, Student

    with sessions() as session:
        places = session.scalars(select(Place)).all()
        students = session.scalars(select(Student)).all()
        # Nearly everyone has a place.
        assert len({p.student_id for p in places}) >= len(students) - 3
        for slot in session.scalars(select(Slot)):
            lessons = timetable.slot_lessons(session, slot.id)
            first = lessons[0]
            members = [p.student_id for p in timetable.places_on(session, slot.id)]
            timetable.check_clashes(
                session, [x.date for x in lessons], first.start, first.minutes, slot.teacher_id,
                slot.room_id, members, ignore=[x.id for x in lessons])
        assert session.scalar(select(Lesson.id)) and session.scalar(select(LessonStudent.id))
