import pytest
from billed import Billed


@pytest.fixture
def school(world):
    world.at("2026-08-20T09:00")
    school = Billed(world).build()
    school.anna = school.place("Anna")  # violin, Mondays 14:00, plain room
    school.ben = school.place("Ben", teacher="t2", start="16:00")
    school.boss = world.client("school", "director")
    world.at("2026-09-08T09:00")
    return school


def test_015_a1_students_per_course_and_instrument_with_waiting(school):
    school.world.client("school", None).post("/public/apply", {
        "parent_name": "N", "email": "new@example.test", "phone": "+420999",
        "first_name": "Nela", "last_name": "N", "birth_date": "2016-01-01", "language": "cs",
        "course_id": school.courses["violin"], "minutes": 45, "privacy": True})
    data = school.boss.get(f"/numbers/students?term_id={school.term()['id']}")
    violin = [r for r in data["instruments"] if r["instrument"] == "violin"][0]
    assert (violin["students"], violin["waiting"]) == (2, 1)
    assert sum(r["students"] for r in data["courses"]) == 2
    school.world.client("school", "teacher").get(
        f"/numbers/students?term_id={school.term()['id']}", expect=403)


def test_015_a2_room_fill_is_booked_share_of_open_hours(school):
    rows = school.boss.get("/numbers/rooms?week_of=2026-09-09")
    plain = [r for r in rows if r["booked_hours"]][0]
    assert plain["booked_hours"] == 1.5 and plain["percent"] == round(150 / plain["open_hours"])
    assert len(rows) == len(school.rooms)


def mark(school, place, date, value):
    lesson = [x for x in school.lessons(place) if x["date"] == date][0]
    school.office.put(f"/lessons/{lesson['id']}/students/{lesson['students'][0]['student_id']}",
                      {"mark": value})


def test_015_a3_a5_hours_per_month_and_outcomes_per_course(school):
    school.world.at("2026-10-01T09:00")
    mark(school, school.anna, "2026-09-07", "attended")
    mark(school, school.anna, "2026-09-14", "not_excused")
    mark(school, school.ben, "2026-09-07", "excused")
    third = [x for x in school.lessons(school.anna) if x["date"] == "2026-09-21"][0]
    school.office.post(f"/lessons/{third['id']}/cancel", {"by": "teacher"})
    school.world.flush()
    rows = school.money.get("/numbers/hours/2026-09")
    assert sorted(r["hours"] for r in rows) == [0.75, 1.5]
    [violin] = [r for r in school.boss.get(f"/numbers/lessons?term_id={school.term()['id']}")
                if r["held"]]
    assert (violin["held"], violin["excused"], violin["not_excused"], violin["cancelled"]) == (
        1, 1, 1, 1)


def test_015_a4_unpaid_invoices_and_total(school):
    school.drafts()
    school.send()
    data = school.money.get("/numbers/unpaid")
    assert [i["owed"] for i in data["invoices"]] == [7800, 7800] and data["total"] == 15600
