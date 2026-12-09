import pytest
from billed import Billed
from billing.models import Price, Family

def test_s14(world):
    world.at("2026-08-18T09:00")
    s = Billed(world).build(); s.place("Anna"); s.drafts()   # a draft term invoice, none issued
    print("\ninvoices:", [(i["status"]) for i in s.money.get("/invoices")])
    app = world.apps["billing"]
    with app.state.sessions.begin() as q:
        for p in q.query(Price).all(): q.delete(p)           # the price row is missing for the new place
    s.place("Anna", weekday=2, start="15:00", room="hall")
    for attempt in (1, 2, 3):
        try:
            world.flush(); print("flush", attempt, "ok")
        except Exception as e:
            print("flush", attempt, "raised", type(e).__name__, e)
    # later event: a new family
    s.office.post("/families", {"name": "Later", "parents": [{"name": "L", "email": "l@example.test"}], "students": [{"first_name": "L", "last_name": "L", "birth_date": "2015-01-01"}]})
    try: world.flush()
    except Exception as e: print("flush after new family raised", type(e).__name__)
    with app.state.sessions() as q:
        print("billing knows family 'Later':", q.query(Family).filter(Family.name == "Later").count() == 1)
