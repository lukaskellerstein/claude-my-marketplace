import pytest
from timetabled import Timetabled


@pytest.fixture
def school(world):
    world.at("2026-08-20T09:00")
    school = Timetabled(world).build()
    school.anna = school.place("Anna")
    school.ben = school.place("Ben", start="15:00")
    world.at("2027-01-04T09:00")
    return school


def open_round(school):
    return school.office.post("/reenrolment", {
        "from_term_id": school.term(1)["id"], "term_id": school.term(2)["id"],
        "deadline": "2027-01-15"})


def parent(school, name):
    return school.world.client("school", "parent", school.parents[name])


def answers(school) -> dict[str, str]:
    return {a["student"]: a["answer"] for a in school.office.get("/reenrolment")[0]["answers"]}


def test_007_a1_office_opens_confirmation_with_a_last_date(school):
    school.office.post("/reenrolment", {
        "from_term_id": school.term(1)["id"], "term_id": school.term(2)["id"],
        "deadline": "2027-02-15"}, expect=422)
    open_round(school)
    assert answers(school) == {"Anna X": "waiting", "Ben X": "waiting"}
    # The times are held for them.
    assert school.place("Cyril", term=2, start_date="2027-02-01", expect=422)


def test_007_a2_answers_until_the_end_of_the_date(school):
    open_round(school)
    item = parent(school, "Anna").get("/my/reenrolment")[0]
    parent(school, "Ben").post(f"/my/reenrolment/{item['id']}", {"go_on": True}, expect=404)
    school.world.at("2027-01-15T23:00")
    assert parent(school, "Anna").post(
        f"/my/reenrolment/{item['id']}", {"go_on": True})["answer"] == "yes"
    school.world.at("2027-01-16T00:30")
    late = parent(school, "Ben").get("/my/reenrolment")[0]
    refused = parent(school, "Ben").post(
        f"/my/reenrolment/{late['id']}", {"go_on": True}, expect=422)
    assert refused["detail"] == "deadline_passed"


def test_007_a3_a_confirmed_student_keeps_teacher_time_and_room(school):
    open_round(school)
    item = parent(school, "Anna").get("/my/reenrolment")[0]
    parent(school, "Anna").post(f"/my/reenrolment/{item['id']}", {"go_on": True})
    slots = school.office.get(f"/slots?term_id={school.term(2)['id']}")
    mine = [s for s in slots if s["places"][0]["student"] == "Anna X"][0]
    assert (mine["start"], mine["teacher_id"], mine["room_id"]) == (
        "14:00", school.teachers["t1"], school.rooms["plain"])
    place = mine["places"][0]
    assert place["status"] == "active"
    assert school.office.get(f"/places/{place['id']}/lessons")[0]["date"] == "2027-02-01"


def test_007_a4_after_the_date_the_place_is_free_and_the_first_is_shown(school):
    school.world.client("school", None).post("/public/apply", {
        "parent_name": "W", "email": "w@example.test", "phone": "+420999", "first_name": "Wanda",
        "last_name": "W", "birth_date": "2016-01-01", "course_id": school.courses["violin"],
        "minutes": 45, "privacy": True})
    open_round(school)
    school.world.at("2027-01-15T12:00")
    school.world.jobs()
    assert answers(school)["Ben X"] == "waiting"
    school.world.at("2027-01-16T06:00")
    school.world.jobs()
    school.world.jobs()
    assert answers(school) == {"Anna X": "expired", "Ben X": "expired"}
    assert school.office.get("/freed")[0]["first"]["student"] == "Wanda W"
    school.place("Cyril", term=2, start_date="2027-02-01")  # the old time is free
