import pytest
from timetabled import Timetabled


@pytest.fixture
def school(world):
    world.at("2026-08-20T09:00")
    school = Timetabled(world).build()
    # Mondays at 17:00: Anna with t1 (performing), Ben with t2 in the other room.
    school.anna = school.place("Anna", start="17:00")
    school.ben = school.place("Ben", teacher="t2", room="piano", start="17:00")
    school.cyril = school.place("Cyril", teacher="t2", room="piano", start="14:00")
    world.at("2026-09-08T09:00")
    return school


def plan(school, **extra):
    return school.office.post("/concerts", {
        "title": "Winter", "date": "2026-12-14", "start": "17:00", "minutes": 120,
        "room_id": school.rooms["hall"],
        "program": [{"student_id": school.students["Anna"],
                     "teacher_id": school.teachers["t1"], "piece": "Minuet"}], **extra})


def lesson(school, place, date="2026-12-14"):
    return [x for x in school.lessons(place) if x["date"] == date][0]


def test_018_a1_program_with_photo_consent(school):
    family = school.office.get(f"/families/{school.families['Anna']}")
    family["students"][0]["photo_consent"] = False
    school.office.put(f"/families/{family['id']}", family)
    [item] = plan(school)["program"]
    assert (item["student"], item["piece"], item["photo_consent"]) == ("Anna X", "Minuet", False)
    assert item["teacher"]
    school.world.client("school", "teacher").get("/concerts", expect=403)


def test_018_a2_hall_and_teachers_cannot_be_booked(school):
    school.office.post(f"/concerts/{plan(school)['id']}/confirm")
    teacher = school.world.client("school", "teacher", school.teachers["t1"])
    time = {"course_id": school.courses["violin"], "room_id": school.rooms["plain"],
            "date": "2026-12-14", "start": "18:00", "minutes": 45}
    assert teacher.post("/makeup-times", time, expect=422)["detail"] == "concert_then"
    other = school.world.client("school", "teacher", school.teachers["t2"])
    other.post("/makeup-times", time)
    hall = {**time, "room_id": school.rooms["hall"], "start": "18:45"}
    assert other.post("/makeup-times", hall, expect=422)["detail"] == "concert_then"
    assert plan_refused(school) == "room_busy"


def plan_refused(school):
    return school.office.post("/concerts", {
        "title": "Other", "date": "2026-12-14", "start": "18:00",
        "room_id": school.rooms["hall"]}, expect=422)["detail"]


def test_018_a3_clashing_lessons_are_cancelled_by_the_school(school):
    concert = plan(school)
    assert len(school.office.get(f"/concerts/{concert['id']}/clashes")) == 1
    assert school.office.post(f"/concerts/{concert['id']}/confirm")["cancelled"] == 1
    assert lesson(school, school.anna)["status"] == "cancelled_school"
    assert lesson(school, school.ben)["status"] == "planned"
    school.world.flush()
    parent = school.world.client("school", "parent", school.parents["Anna"])
    assert [r["missed"] for r in parent.get("/my/makeups")["rights"]] == ["2026-12-14"]
    assert any("14. 12. 2026" in m for m in school.world.mail("anna@example.test"))
    # A weekly time made afterwards gives way as well.
    dan = school.place("Dan", start="18:00", teacher="t1")
    school.world.jobs()
    assert lesson(school, dan)["status"] == "cancelled_school"


def test_018_a4_parents_see_their_childs_part(school):
    parent = school.world.client("school", "parent", school.parents["Anna"])
    concert = plan(school)
    assert parent.get("/my/concerts") == []  # not confirmed yet
    school.office.post(f"/concerts/{concert['id']}/confirm")
    [mine] = parent.get("/my/concerts")
    assert mine["parts"][0]["piece"] == "Minuet" and mine["start"] == "17:00"
    other = school.world.client("school", "parent", school.parents["Ben"])
    assert other.get("/my/concerts") == []
