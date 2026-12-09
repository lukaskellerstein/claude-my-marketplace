import pytest
from school_setup import School

from identity import sample as identity_sample
from school import sample as school_sample


@pytest.fixture
def school(world):
    return School(world).build()


def family(**changes) -> dict:
    return {
        "name": "Novák",
        "language": "cs",
        "parents": [{"name": "Jana", "email": "Jana@example.test", "phone": "+420111"}],
        "students": [
            {"first_name": "Eliška", "last_name": "Nováková", "birth_date": "2016-05-01"}
        ],
        **changes,
    }


def test_004_a1_office_adds_and_edits_families_also_an_adult_student(school):
    office = school.office
    saved = office.post("/families", family())
    adult = office.post("/families", family(
        name="Adult", parents=[{"name": "Petr", "email": "petr@example.test"}],
        students=[{"first_name": "Petr", "last_name": "A", "birth_date": "1960-01-01"}]))
    assert len(adult["students"]) == len(adult["parents"]) == 1
    changed = office.put(f"/families/{saved['id']}", {**family(), "name": "Nováková",
                         "students": saved["students"]})
    assert changed["name"] == "Nováková" and len(changed["students"]) == 1
    assert [f["name"] for f in office.get("/families?q=elišk")] == ["Nováková"]


def test_004_a2_two_parent_emails_and_both_can_sign_in(school):
    world = school.world
    two = [{"name": "A", "email": "a@example.test"}, {"name": "B", "email": "b@example.test"}]
    school.office.post("/families", family(parents=two + [{"name": "C", "email": "c@x.test"}]),
                       expect=422)
    school.office.post("/families", family(parents=two))
    school.office.post("/families", family(name="Other", parents=two[:1]), expect=422)
    world.flush()
    anyone = world.client("identity", None)
    for email in ("a@example.test", "b@example.test"):
        anyone.post("/parent/link", {"email": email}, expect=202)
    world.flush()
    assert world.mail("a@example.test") and world.mail("b@example.test")


def test_004_a3_a_parent_sees_and_edits_only_their_family(school):
    mine = school.office.post("/families", family())
    other = school.office.post("/families", family(
        name="Other", parents=[{"name": "O", "email": "o@example.test"}]))
    me = school.world.client("school", "parent", mine["parents"][0]["id"])
    assert me.get("/my/family")["id"] == mine["id"]
    changed = me.put("/my/family", {
        "language": "en",
        "parents": [{"id": mine["parents"][0]["id"], "name": "Jana N", "phone": "+420222"}],
        "students": [{"id": mine["students"][0]["id"], "photo_consent": True}]})
    assert changed["language"] == "en" and changed["students"][0]["photo_consent"] is True
    me.put("/my/family", {"language": "en", "students": [
        {"id": other["students"][0]["id"], "photo_consent": True}]}, expect=404)
    me.get(f"/families/{other['id']}", expect=403)


def test_004_a4_only_office_and_director_see_all_families(school):
    school.office.post("/families", family())
    assert school.director.get("/families")
    for role in ("teacher", "parent"):
        school.world.client("school", role).get("/families", expect=403)


def test_004_a5_one_command_loads_the_sample_data_once(world):
    identity_sample.load(world.apps["identity"].state.sessions, "sample password 1")
    sessions = world.apps["school"].state.sessions
    assert school_sample.load(sessions) is True
    assert school_sample.load(sessions) is False
    world.flush()
    office = world.client("school", "office")
    buildings = office.get("/setup/buildings")
    assert len(buildings) == 2 and sum(len(b["rooms"]) for b in buildings) == 11
    assert len(office.get("/teachers")) == 22
    assert 38 <= len(office.get("/families")) <= 42
    year = office.get("/setup/years")[0]
    breaks = {(c["start"], c["end"]) for c in year["closures"] if c["kind"] == "break"}
    assert breaks == {
        ("2026-10-29", "2026-10-30"), ("2026-12-23", "2027-01-03"), ("2027-01-29", "2027-01-29"),
        ("2027-03-08", "2027-03-12"), ("2027-03-25", "2027-03-25")}
    prices = office.get(f"/setup/years/{year['id']}/prices")
    assert sorted(p["amount"] for p in prices) == [2400, 2900, 3200, 5400, 7800, 10200]


def test_004_a6_starting_loads_no_sample_data(world):
    office = world.client("school", "office")
    for app in world.apps.values():
        with __import__("fastapi.testclient").testclient.TestClient(app):
            pass
    assert office.get("/families") == [] == office.get("/setup/buildings")
