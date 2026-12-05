from repro import *
import logging
s = school()
choir = s.office.post("/setup/courses", {"kind": "group", "name_cs": "Sbor", "name_en": "Choir",
        "price_group": "choir", "minutes": 45, "size_limit": 10, "min_age": 7, "max_age": 12})["id"]
s.courses["choir"] = choir
s.office.put("/teachers/t1-id/courses", [{"course_id": c, "building_id": b}
             for c in s.courses.values() for b in s.buildings.values()])
s.place("Anna")
print("drafts:", s.drafts()); print("Anna invoices:", inv(s, "Anna"))
s.place("Anna", course="choir", start="16:00")      # no price for 'choir'
def deliver(label):
    try:
        s.world.flush(); print(label, "-> delivered")
    except Exception as e:
        print(label, "-> handler raised", type(e).__name__ + ":", e)
deliver("1st delivery"); deliver("redelivery")
print("office now sets the price")
s.director.put(f"/setup/years/{s.year['id']}/prices", {"price_group": "choir", "minutes": 45, "amount": 3000})
s.office.post("/families", {"name": "Newcomer", "parents": [{"name": "N", "email": "n@example.test"}],
              "students": [{"first_name": "Nia", "last_name": "N", "birth_date": "2016-01-01"}]})
for i in range(3): deliver(f"retry {i+1} after price set")
from sqlalchemy import select
from billing.models import Price, Family
with s.world.apps["billing"].state.sessions() as db:
    print("billing has choir price:", bool(db.scalar(select(Price).where(Price.price_group == "choir"))))
    print("billing has family Newcomer:", bool(db.scalar(select(Family).where(Family.name == "Newcomer"))))
