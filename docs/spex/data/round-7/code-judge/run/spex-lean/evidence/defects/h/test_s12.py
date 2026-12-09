import pytest
from billed import Billed
from billing.models import Price, Family

def test_s12(world):
    world.at("2026-08-18T09:00")
    school = Billed(world).build()
    school.place("Anna"); school.drafts()          # draft exists, no issued term invoice
    with world.apps["billing"].state.sessions.begin() as s:
        from sqlalchemy import delete
        s.execute(delete(Price).where(Price.price_group == "theory"))   # price for the 2nd place missing
    school.office.post("/places", {"student_id": school.students["Anna"], "slot_id": None, "start_date": "2026-09-01",
                                   "slot": school.slot(course="theory", room="hall", weekday=2)})
    try:
        world.flush()
        print("flush OK (no error)")
    except Exception as e:
        print("flush raised:", type(e).__name__, e)
    school.director.put(f"/setup/years/{school.year['id']}/prices", {"price_group": "theory", "minutes": 45, "amount": 2900})
    for k in range(2):
        try:
            world.flush(); print("flush after price re-sent: OK")
        except Exception as e:
            print("flush after price re-sent: still raises", type(e).__name__, e)
    with world.apps["billing"].state.sessions() as s:
        print("theory prices in billing:", s.query(Price).filter(Price.price_group == "theory").count())
