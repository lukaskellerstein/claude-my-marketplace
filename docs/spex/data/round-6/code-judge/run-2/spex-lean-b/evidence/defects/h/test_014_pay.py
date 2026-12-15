import subprocess
import sys
from pathlib import Path

import pytest
from billed import Billed

from billing import pay

BACKEND = Path(__file__).resolve().parents[1]


@pytest.fixture
def school(world):
    world.at("2026-08-20T09:00")
    school = Billed(world).build()
    school.anna = school.place("Anna")  # Mondays with t1, 45 minutes: 7, 14, 21 September
    school.theory = school.office.post(
        "/slots", school.slot(course="theory", room="hall", weekday=2))
    for name in ("Ben", "Cyril"):
        school.office.post("/places", {"student_id": school.students[name],
                                       "slot_id": school.theory["id"],
                                       "start_date": "2026-09-01"})
    school.boss = world.client("billing", "director")
    world.flush()
    return school


def lessons(school, month="2026-09"):
    found = {}
    for day in (1, 7, 14, 21, 28):
        for x in school.office.get(f"/timetable?week_of={month}-{day:02d}"):
            if x["students"] and x["date"].startswith(month):
                found[x["id"]] = x
    return sorted(found.values(), key=lambda x: (x["date"], x["start"]))


def mark_all(school, marks=("attended",)):
    school.world.at("2026-10-01T09:00")
    for index, lesson in enumerate(lessons(school)):
        if lesson["status"] != "planned":
            continue
        for student in lesson["students"]:
            school.office.put(f"/lessons/{lesson['id']}/students/{student['student_id']}",
                              {"mark": marks[index % len(marks)]})
    school.world.flush()


def rates(school, individual=400, group=500):
    school.boss.put(f"/rates/{school.teachers['t1']}",
                    {"individual": individual, "group": group})


def test_014_a1_only_the_director_sets_both_rates(school):
    path = f"/rates/{school.teachers['t1']}"
    school.money.put(path, {"individual": 1, "group": 2}, expect=403)
    school.boss.put(path, {"individual": -1, "group": 2}, expect=422)
    rates(school)
    mine = [r for r in school.money.get("/rates") if r["teacher_id"] == school.teachers["t1"]][0]
    assert (mine["individual"], mine["group"]) == (400, 500)


def test_014_a2_pay_rounds_down_once():
    assert pay.pay_of(135, 45, 400, 500) == 1275
    assert pay.pay_of(45, 45, 333, 334) == 500  # 500.25


def test_014_a2_marked_lessons_count_cancelled_do_not(school):
    rates(school)
    items = lessons(school)
    mondays = [x for x in items if x["date"] in ("2026-09-07", "2026-09-14", "2026-09-21")]
    school.office.post(f"/lessons/{mondays[0]['id']}/cancel", {"by": "teacher"})
    mark_all(school, ("attended", "excused", "not_excused"))
    [row] = school.money.get("/months/2026-09")["rows"]
    done = [x for x in lessons(school) if x["status"] == "planned"]
    mine = sum(1 for x in done if len(x["students"]) == 1)
    group = sum(1 for x in done if len(x["students"]) == 2)
    assert mine == len(mondays) - 1 and group > 0 and items
    assert row["individual_hours"] == mine * 0.75 and row["group_hours"] == group * 0.75
    assert row["pay"] == pay.pay_of(mine * 45, group * 45, 400, 500)


def test_014_a2_makeup_and_trial_lessons_count(school):
    rates(school)
    school.world.at("2026-08-25T09:00")
    school.world.client("school", None).post("/public/apply", {
        "parent_name": "N", "email": "new@example.test", "phone": "+420999",
        "first_name": "Nela", "last_name": "N", "birth_date": "2016-01-01", "language": "cs",
        "course_id": school.courses["violin"], "minutes": 45, "privacy": True})
    application = school.office.get("/applications")[0]
    school.office.post(f"/applications/{application['id']}/trial", {
        "teacher_id": school.teachers["t1"], "room_id": school.rooms["plain"],
        "date": "2026-09-08", "start": "17:00", "minutes": 45})
    makeup = school.world.client("school", "teacher", school.teachers["t1"]).post(
        "/makeup-times", {"course_id": school.courses["violin"], "date": "2026-09-22",
                          "room_id": school.rooms["plain"], "start": "17:00", "minutes": 45})
    monday = [x for x in lessons(school) if x["date"] == "2026-09-14"][0]
    school.office.post(f"/lessons/{monday['id']}/cancel", {"by": "school"})
    school.world.at("2026-09-09T09:00")
    parent = school.world.client("school", "parent", school.parents["Anna"])
    [right] = parent.get("/my/makeups")["rights"]
    parent.post(f"/my/makeups/{right['id']}/book", {"lesson_id": makeup["id"]})
    mark_all(school)
    planned = [x for x in lessons(school) if x["status"] == "planned"]
    assert {"trial", "makeup"} <= {x["kind"] for x in planned}
    [row] = school.money.get("/months/2026-09")["rows"]
    alone = [x for x in planned if len(x["students"]) == 1]
    assert row["individual_hours"] == len(alone) * 0.75


def test_014_a3_an_unmarked_lesson_stops_the_close_and_is_shown(school):
    rates(school)
    school.world.at("2026-10-01T09:00")
    assert school.money.post("/months/2026-09/close", expect=422)["detail"] == "month_unmarked"
    shown = school.money.get("/months/2026-09")["unmarked"]
    assert len(shown) == len(lessons(school)) and shown[0]["teacher"]
    mark_all(school)
    school.money.post("/months/2026-09/close")


def test_014_a4_a5_the_file_and_a_closed_month_never_changes(school):
    mark_all(school)
    assert school.money.post("/months/2026-09/close", expect=422)["detail"] == "rate_missing"
    rates(school)
    school.money.get("/months/2026-09/csv", expect=404)
    closed = school.money.post("/months/2026-09/close")
    text = school.money.get("/months/2026-09/csv").content.decode("utf-8-sig")
    header, row = text.strip().splitlines()
    assert header.startswith("Měsíc;Učitel;")
    assert row.split(";")[-1] == str(closed["rows"][0]["pay"]) and "," in row
    rates(school, 999, 999)
    school.world.flush()
    lesson = lessons(school)[0]
    path = f"/lessons/{lesson['id']}/students/{lesson['students'][0]['student_id']}"
    assert school.office.put(path, {"mark": None}, expect=422)["detail"] == "month_closed"
    assert school.money.get("/months/2026-09")["rows"] == closed["rows"]
    assert school.money.get("/months/2026-09/csv").content.decode("utf-8-sig") == text
    school.money.post("/months/2026-09/close", expect=422)


def test_014_a2_the_sample_command_announces_its_lessons():
    """Run on its own, as the command does: without this, billing never hears of them."""
    code = "import sys, school.sample; sys.exit('school.announce' not in sys.modules)"
    assert subprocess.run([sys.executable, "-c", code], cwd=BACKEND, timeout=30).returncode == 0
