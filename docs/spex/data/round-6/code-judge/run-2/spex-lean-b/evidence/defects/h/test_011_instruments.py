import pytest
from sqlalchemy import select
from timetabled import Timetabled

from billing import sample
from billing.models import Charge, Instrument


@pytest.fixture
def school(world):
    world.at("2026-08-20T09:00")
    school = Timetabled(world).build()
    school.money = world.client("billing", "office")
    return school


def violin(school, number="V-01", **extra):
    return school.money.post("/instruments", {"number": number, "kind": "violin", "size": "1/2",
                                              "condition": "ok", **extra})


def rent(school, instrument, student="Anna", term=1, expect=None):
    return school.money.post("/rentals", {"instrument_id": instrument["id"],
                                          "student_id": school.students[student],
                                          "term_id": school.term(term)["id"]}, expect=expect)


def charges(school):
    with school.world.apps["billing"].state.sessions() as session:
        return sorted((c.kind, c.amount) for c in session.scalars(select(Charge)))


def test_011_a1_register_with_unique_number_kind_size_condition(school):
    violin(school)
    school.money.post("/instruments", {"number": "V-01", "kind": "cello"}, expect=422)
    saved = school.money.get("/instruments")[0]
    assert (saved["size"], saved["condition"]) == ("1/2", "ok")
    school.world.client("billing", "teacher").get("/instruments", expect=403)


def test_011_a2_rented_or_in_repair_cannot_be_rented(school):
    one, broken = violin(school), violin(school, "V-02", in_repair=True)
    assert rent(school, broken, expect=422)["detail"] == "in_repair"
    rent(school, one)
    assert rent(school, one, "Ben", expect=422)["detail"] == "already_rented"


def test_011_a3_a4_rental_return_rent_and_one_deposit(school):
    one = violin(school)
    first = rent(school, one)
    assert charges(school) == [("deposit", 2000), ("rent", 900)]
    kept = school.money.post(f"/rentals/{first['id']}/renew",
                             {"term_id": school.term(2)["id"]})
    assert charges(school) == [("deposit", 2000), ("rent", 900), ("rent", 900)]
    assert rent(school, one, "Ben", expect=422)
    back = school.money.post(f"/rentals/{kept['id']}/return", {"good": True, "note": "fine"})
    assert back["returned_on"] and school.money.get("/instruments")[0]["condition"] == "fine"
    rent(school, one, "Ben", term=2)


def test_011_a5_deposit_paid_back_only_after_a_good_return_and_once(school):
    one, two = violin(school), violin(school, "V-02")
    first, second = rent(school, one), rent(school, two, "Ben")
    path = f"/rentals/{first['id']}/deposit-returned"
    school.money.post(path, expect=422)
    school.money.post(f"/rentals/{first['id']}/return", {"good": True})
    assert school.money.post(path)["deposit_returned_on"] == "2026-08-20"
    assert school.money.post(path, expect=422)["detail"] == "deposit_already_returned"
    school.money.post(f"/rentals/{second['id']}/return", {"good": False})
    school.money.post(f"/rentals/{second['id']}/deposit-returned", expect=422)


def test_011_a6_sample_data_makes_about_forty_instruments(world):
    sessions = world.apps["billing"].state.sessions
    assert sample.load(sessions) and not sample.load(sessions)
    with sessions() as session:
        items = session.scalars(select(Instrument)).all()
    assert len(items) == 40
    assert {i.size for i in items if i.kind == "violin"} == {"1/4", "1/2", "3/4", "4/4"}
