from common_repro import *
from sqlalchemy import select
from billing.models import Price, Family
from fastapi.testclient import TestClient

w, s = setup()
s.place("Anna")
s.drafts()
print("draft invoices:", [(i["customer"]["name"], i["status"], i["total"]) for i in s.invoices()])
choir = s.office.post("/setup/courses", {"kind": "group", "name_cs": "Sbor", "name_en": "Choir",
    "price_group": "choir", "minutes": 45, "size_limit": 5, "min_age": 5, "max_age": 18})["id"]
s.courses["choir"] = choir
s.office.put("/teachers/t1-id/courses", [{"course_id": c, "building_id": b}
    for c in s.courses.values() for b in s.buildings.values()])
w.flush()
print("office gives Anna a choir place; choir 45 min has no price")
s.place("Anna", course="choir", weekday=1)
for attempt in range(1, 6):
    print("delivery", attempt, pump(w))
print("director now sets the missing price")
s.director.put(f"/setup/years/{s.year['id']}/prices", {"price_group": "choir", "minutes": 45, "amount": 2000})
s.office.post("/families", {"name": "Later", "parents": [{"name": "L", "email": "later@example.test"}], "students": []})
for attempt in range(6, 9):
    print("delivery", attempt, pump(w))
print(stuck_on(w, "billing"))
with w.apps["billing"].state.sessions() as db:
    print("choir price in billing:", db.scalars(select(Price.amount).where(Price.price_group == "choir")).all())
    print("family 'Later' in billing:", db.scalars(select(Family.name).where(Family.name == "Later")).all())
inst = s.money.post("/instruments", {"number": "V1", "kind": "violin"})

r = s.money.post("/rentals", {"instrument_id": inst["id"], "student_id": s.students["Anna"],
                              "term_id": s.term(1)["id"]}, expect=201)
print("POST /rentals for Anna -> 201 (no 500):", r["student"], r["number"])
