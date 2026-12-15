import sys
sys.path.insert(0, "/Users/lukaskellerstein/.cache/spex-bench/round-7/judge/spex-lean/clean/backend/tests")
import pytest
from timetabled import Timetabled
from school.models import ClosedMonth


@pytest.fixture
def school(world):
    world.at("2026-08-20T09:00")
    s = Timetabled(world).build()
    s.anna = s.place("Anna")
    world.at("2026-09-08T09:00")
    return s


def test_s2_1(school):
    app = school.world.apps["school"]
    with app.state.sessions.begin() as s:
        s.add(ClosedMonth(month="2026-10"))
    r = school.office.post(f"/teachers/{school.teachers['t1']}/ill",
                           {"first": "2026-09-14", "last": "2026-10-05"}, expect=422)
    print("ILL RESPONSE:", r)
    week = school.office.get("/timetable?week_of=2026-09-14")
    print("STATUSES 2026-09-14 week:", [x["status"] for x in week])
    assert r.get('detail') != 'month_closed', 'ill-report refused with month_closed; no lesson cancelled'


def test_s2_2(school):
    w = school.world
    visitor = w.client("school", None)
    fam = school.office.get("/families")
    print("FAMILIES BEFORE:", [(f.get("name"), f.get("students")) for f in fam] if isinstance(fam, list) else fam)
    victim = [p for f in school.office.get("/families") for p in []]
    # find an existing parent email
    famid = school.office.get("/families")[0]["id"]
    detail = school.office.get(f"/families/{famid}")
    email = detail["parents"][0]["email"]
    print("VICTIM EMAIL:", email)
    body = {"parent_name": "Attacker", "email": email, "phone": "+420111", "language": "en",
            "first_name": "Bogus", "last_name": "Child", "birth_date": "2015-05-05",
            "course_id": school.courses["violin"], "minutes": 45, "privacy": True}
    print("APPLY:", visitor.post("/public/apply", body))
    after = school.office.get(f"/families/{famid}")
    print("VICTIM FAMILY STUDENTS AFTER:", [s["first_name"] for s in after["students"]])
    print("APPLICATIONS:", [(a["student"], a["family_id"] == famid) for a in school.office.get("/applications")])
    w.flush()
    print("family.saved events:", len(w.events("family.saved")), " parent.invite:", w.events("parent.invite"))
    assert "Bogus" in [s["first_name"] for s in after["students"]]
