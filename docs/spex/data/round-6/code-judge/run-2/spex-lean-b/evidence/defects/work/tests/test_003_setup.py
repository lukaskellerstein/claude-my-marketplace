import pytest
from school_setup import YEAR, School


@pytest.fixture
def school(world):
    return School(world).build()


def test_003_a1_buildings_rooms_equipment_and_opening_hours(school):
    main = [b for b in school.office.get("/setup/buildings") if b["name"] == "main"][0]
    rooms = {r["name"]: r for r in main["rooms"]}
    assert rooms["piano"]["has_piano"] and rooms["drums"]["is_drum"]
    assert rooms["hall"]["capacity"] == 20
    assert main["hours"][0] == {**main["hours"][0], "weekday": 0, "start": "13:00", "end": "20:00"}
    school.world.client("school", "teacher").post("/setup/buildings", {"name": "x"}, expect=403)


def test_003_a2_year_with_two_terms_holidays_and_breaks(school):
    year = school.office.get("/setup/years")[0]
    assert [(t["start"], t["end"]) for t in year["terms"]] == [
        ("2026-09-01", "2027-01-31"), ("2027-02-01", "2027-06-30")]
    days = {c["start"] for c in year["closures"] if c["kind"] == "holiday"}
    # Public holidays are there already, Easter included.
    assert {"2026-09-28", "2026-10-28", "2026-11-17", "2027-03-26", "2027-03-29"} <= days
    assert "2026-07-05" not in days
    assert any(c["kind"] == "break" for c in year["closures"])
    school.office.post("/setup/years", {**YEAR, "name": "x", "term1_end": "2027-03-01"},
                       expect=422)


def test_003_a3_group_course_needs_size_and_ages(school):
    school.office.post("/setup/courses", {"kind": "group", "name_cs": "S", "name_en": "S",
                                          "minutes": 60}, expect=422)


def test_003_a4_only_the_director_sets_prices_and_years_are_separate(school):
    path = f"/setup/years/{school.year['id']}/prices"
    body = {"price_group": "individual", "minutes": 30, "amount": 5600}
    school.office.put(path, body, expect=403)
    later = school.office.post("/setup/years", {
        "name": "2027/28", "term1_start": "2027-09-01", "term1_end": "2028-01-31",
        "term2_start": "2028-02-01", "term2_end": "2028-06-30"})
    school.director.put(f"/setup/years/{later['id']}/prices", body)
    old = {(p["price_group"], p["minutes"]): p["amount"] for p in school.office.get(path)}
    assert old[("individual", 30)] == 5400
    school.world.flush()
    assert school.world.events("price.saved")[-1]["amount"] == 5600


def test_003_a5_office_keeps_what_teachers_teach(school):
    teacher = school.office.get(f"/teachers/{school.teachers['t1']}")
    assert teacher["name"] == "T1"
    assert len(teacher["teaches"]) == len(school.courses) * 2


def test_003_a6_teacher_hours_inside_opening_hours(school):
    me = school.world.client("school", "teacher", school.teachers["t1"])
    good = [{"building_id": school.buildings["garden"], "weekday": 1, "start": "13:00",
             "end": "15:00"}]
    me.put("/teachers/me/hours", good)
    assert me.get("/teachers/me")["hours"][0]["end"] == "15:00"
    me.put("/teachers/me/hours", [{**good[0], "weekday": 4}], expect=422)  # garden is closed
    me.put("/teachers/me/hours", [{**good[0], "start": "12:00"}], expect=422)
    me.put(f"/teachers/{school.teachers['t2']}/hours", good, expect=403)
    school.office.put(f"/teachers/{school.teachers['t2']}/hours", good)
