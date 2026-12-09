import re

import pytest
from timetabled import Timetabled


@pytest.fixture
def school(world):
    world.at("2026-08-20T09:00")
    return Timetabled(world).build()


def visitor(school):
    return school.world.client("school", None)


def apply(school, email="new@example.test", child="Nela", course="violin", expect=None, **extra):
    body = {"parent_name": "Nová", "email": email, "phone": "+420999", "language": "en",
            "first_name": child, "last_name": "N", "birth_date": "2016-01-01",
            "course_id": school.courses[course], "minutes": 45, "preferred": "Mondays",
            "plays": "recorder", "privacy": True, **extra}
    return visitor(school).post("/public/apply", body, expect=expect)


def applications(school) -> list[dict]:
    return sorted(school.office.get("/applications"), key=lambda a: a["student"])


def parent_of(school, application):
    family = school.office.get(f"/families/{application['family_id']}")
    return school.world.client("school", "parent", family["parents"][0]["id"])


def offer(school, application, expect=None, start_date="2026-09-01", **slot):
    return school.office.post(
        f"/applications/{application['id']}/offer",
        {"student_id": application["student_id"], "start_date": start_date,
         "slot": school.slot(**slot)}, expect=expect)


def test_006_a1_a_visitor_applies_after_acknowledging_privacy(school):
    refused = apply(school, privacy=False, expect=422)
    assert refused["detail"] == "privacy_not_acknowledged" and applications(school) == []
    apply(school)
    saved = applications(school)[0]
    assert saved["student"] == "Nela N" and saved["plays"] == "recorder"
    school.world.flush()
    link = school.world.mail("new@example.test")[0]
    assert "Sign in to Songthrush" in link and re.search(r"/parent/enter#\S+", link)


def test_006_a2_free_trial_lesson_obeys_the_rules(school):
    apply(school)
    application = applications(school)[0]
    school.place("Anna")  # Monday 14:00 with t1 in the plain room
    path = f"/applications/{application['id']}/trial"
    body = {"teacher_id": school.teachers["t1"], "room_id": school.rooms["plain"],
            "date": "2026-09-07", "start": "14:00"}
    assert school.office.post(path, body, expect=422)["detail"] == "teacher_busy"
    invited = school.office.post(path, {**body, "start": "15:00"})
    assert invited["trial"]["start"] == "15:00"
    lessons = school.office.get("/timetable?week_of=2026-09-07")
    assert [x["kind"] for x in lessons if x["start"] == "15:00"] == ["trial"]
    school.world.flush()
    assert len(school.world.events("place.saved")) == 1  # only Anna: a trial costs nothing


def test_006_a3_an_offer_holds_the_time(school):
    apply(school)
    apply(school, email="two@example.test", child="Olga")
    first, second = applications(school)
    assert offer(school, first)["status"] == "offered"
    assert offer(school, second, expect=422)["detail"] == "teacher_busy"
    assert school.place("Anna", expect=422)["detail"] == "teacher_busy"
    school.world.flush()
    assert school.world.events("place.saved") == []
    assert school.world.events("notify")[-1]["kind"] == "offer"


def test_006_a4_parent_accepts_or_declines(school):
    apply(school)
    apply(school, email="two@example.test", child="Olga")
    first, second = applications(school)
    offer(school, first)
    offer(school, second, start="16:00")
    school.world.flush()
    parent = parent_of(school, first)
    assert parent.get("/my/lessons?since=2026-09-01&until=2026-09-30") == []
    other = parent_of(school, second)
    other.post(f"/my/applications/{first['id']}/answer", {"accept": True}, expect=404)
    assert parent.post(f"/my/applications/{first['id']}/answer", {"accept": True})[
        "status"] == "accepted"
    assert parent.get("/my/lessons?since=2026-09-01&until=2026-09-30")
    other.post(f"/my/applications/{second['id']}/answer", {"accept": False})
    school.place("Anna", start="16:00")  # the declined time is free again
    school.world.flush()
    assert {e["student_name"] for e in school.world.events("place.saved")} == {"Nela N", "Anna X"}


def test_006_a5_a6_waiting_list_by_arrival_and_first_shown_when_free(school):
    school.world.at("2026-08-20T10:00")
    apply(school, email="second@example.test", child="Second")
    school.world.at("2026-08-20T09:00")
    apply(school, email="first@example.test", child="First")
    apply(school, course="piano", child="Pia")
    lists = {x["course_cs"]: [a["student"] for a in x["applications"]]
             for x in school.office.get("/waiting-list")}
    assert lists == {"violin": ["First N", "Second N"], "piano": ["Pia N"]}
    assert school.office.get("/freed") == []
    place = school.place("Anna")
    school.office.post(f"/places/{place['id']}/end", {"end_date": "2026-10-01"})
    assert [f["first"]["student"] for f in school.office.get("/freed")] == ["First N"]


def test_006_a7_a_place_starts_in_mid_term(school):
    apply(school)
    application = applications(school)[0]
    offered = offer(school, application, start_date="2026-11-09")
    parent_of(school, application).post(
        f"/my/applications/{offered['id']}/answer", {"accept": True})
    lessons = school.office.get(f"/places/{offered['place_id']}/lessons")
    assert lessons[0]["date"] == "2026-11-09"
    school.world.flush()
    event = school.world.events("place.saved")[-1]
    assert event["lessons"] == len(lessons) < event["total_lessons"]
