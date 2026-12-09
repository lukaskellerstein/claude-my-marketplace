import pytest
from timetabled import Timetabled


@pytest.fixture
def school(world):
    world.at("2026-08-20T09:00")
    school = Timetabled(world).build()
    school.anna = school.place("Anna")  # Mondays 14:00 with t1
    world.at("2026-09-08T09:00")
    return school


def teacher(school, key="t1"):
    return school.world.client("school", "teacher", school.teachers[key])


def parent(school, name="Anna"):
    return school.world.client("school", "parent", school.parents[name])


def lesson(school, date, place=None):
    return [x for x in school.lessons(place or school.anna) if x["date"] == date][0]


def entry(school, date) -> str:
    return f"/lessons/{lesson(school, date)['id']}/students/{school.students['Anna']}"


def test_008_a1_teacher_marks_and_corrects_own_lessons(school):
    path = entry(school, "2026-09-07")
    teacher(school, "t2").put(path, {"mark": "attended"}, expect=403)
    assert teacher(school).put(path, {"mark": "attended"})["students"][0]["mark"] == "attended"
    assert teacher(school).put(path, {"mark": "not_excused"})["students"][0]["mark"] == (
        "not_excused")
    teacher(school).put(entry(school, "2026-09-14"), {"mark": "attended"}, expect=422)
    school.world.flush()
    assert school.world.events("lesson.saved")[-1]["marks"] == ["not_excused"]


def test_008_a2_parents_read_the_notes_of_their_own_child(school):
    path = entry(school, "2026-09-07")
    teacher(school).put(path, {"mark": "attended"})
    teacher(school).put(path, {"note": "Practise the scale."})
    seen = parent(school).get("/my/lessons?since=2026-09-07&until=2026-09-07")
    assert seen[0]["students"][0] == {**seen[0]["students"][0], "mark": "attended",
                                      "note": "Practise the scale."}
    assert parent(school, "Ben").get("/my/lessons?since=2026-09-07&until=2026-09-07") == []


@pytest.mark.parametrize("now,mark", [("2026-09-13T14:00", "excused"),
                                      ("2026-09-13T14:01", "not_excused")])
def test_008_a3_the_24_hour_rule(school, now, mark):
    school.world.at(now)
    target = lesson(school, "2026-09-14")
    body = {"student_id": school.students["Anna"]}
    parent(school, "Ben").post(f"/my/lessons/{target['id']}/excuse", body, expect=404)
    assert parent(school).post(f"/my/lessons/{target['id']}/excuse", body) == {"mark": mark}


def test_008_a4_cancel_by_teacher_or_by_school(school):
    first, second = lesson(school, "2026-09-14"), lesson(school, "2026-09-21")
    teacher(school).post(f"/lessons/{first['id']}/cancel", {"by": "school"}, expect=403)
    assert teacher(school).post(f"/lessons/{first['id']}/cancel", {"by": "teacher"})[
        "status"] == "cancelled_teacher"
    assert school.office.post(f"/lessons/{second['id']}/cancel", {"by": "school"})[
        "status"] == "cancelled_school"
    school.world.flush()
    told = [e for e in school.world.events("notify") if e["kind"] == "cancellation"]
    assert told[0]["params"]["date"] == "2026-09-14" and told[1]["params"]["by"] == "school"
    assert school.office.post(f"/lessons/{first['id']}/restore")["status"] == "planned"


def test_008_a5_all_lessons_of_an_ill_teacher_in_one_step(school):
    school.place("Ben", start="15:00", weekday=1)
    school.place("Cyril", teacher="t2", room="piano")
    result = school.office.post(f"/teachers/{school.teachers['t1']}/ill",
                                {"first": "2026-09-14", "last": "2026-09-20"})
    assert result == {"cancelled": 2}
    week = school.office.get("/timetable?week_of=2026-09-14")
    assert sorted(x["status"] for x in week) == [
        "cancelled_teacher", "cancelled_teacher", "planned"]


def test_008_a6_a_cancelled_group_lesson_moves(school):
    group = school.office.post("/slots", school.slot(course="theory", room="hall", weekday=2))
    place = school.office.post("/places", {"student_id": school.students["Ben"],
                                           "slot_id": group["id"], "start_date": "2026-09-01"})
    old = lesson(school, "2026-09-16", place)
    body = {"date": "2026-09-18", "start": "14:00", "room_id": school.rooms["hall"]}
    school.office.post(f"/lessons/{old['id']}/move", body, expect=422)  # not cancelled yet
    school.office.post(f"/lessons/{old['id']}/cancel", {"by": "teacher"})
    school.place("Cyril", teacher="t2", room="hall", weekday=4)
    refused = school.office.post(f"/lessons/{old['id']}/move", body, expect=422)
    assert refused["detail"] == "room_busy"
    new = school.office.post(f"/lessons/{old['id']}/move", {**body, "start": "16:00"})
    assert new["students"][0]["name"] == "Ben X"
    dates = [x["date"] for x in parent(school, "Ben").get(
        "/my/lessons?since=2026-09-15&until=2026-09-20")]
    assert dates == ["2026-09-16", "2026-09-18"]


def test_008_a_student_who_joins_later_is_on_the_moved_lesson(world):
    from timetabled import Timetabled

    world.at("2026-08-20T09:00")
    school = Timetabled(world).build()
    group = school.office.post("/slots", school.slot(course="theory", room="hall", weekday=2))

    def join(name):
        return school.office.post("/places", {"student_id": school.students[name],
                                              "slot_id": group["id"], "start_date": "2026-09-01"})

    first = join("Ben")
    lost = school.lessons(first)[2]
    school.office.post(f"/lessons/{lost['id']}/cancel", {"by": "school"})
    new = school.office.post(f"/lessons/{lost['id']}/move", {
        "date": "2026-11-06", "start": "16:00", "room_id": school.rooms["hall"]})
    assert new["id"] in {x["id"] for x in school.lessons(join("Cyril"))}
