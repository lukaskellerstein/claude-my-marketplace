"""ROO-1 over the tree's real NatsBus and a real NATS JetStream (billing's consumer only)."""
import asyncio, logging, sys
from repro import *
from common import events
from sqlalchemy import select
from billing.models import Price, Family

logging.basicConfig(level=logging.CRITICAL)
URL = sys.argv[1]

def setup():
    s = school()                         # set up over the memory bus, all delivered
    s.courses["choir"] = s.office.post("/setup/courses", {"kind": "group", "name_cs": "Sbor",
        "name_en": "Choir", "price_group": "choir", "minutes": 45, "size_limit": 10,
        "min_age": 7, "max_age": 12})["id"]
    s.office.put("/teachers/t1-id/courses", [{"course_id": c, "building_id": b}
        for c in s.courses.values() for b in s.buildings.values()])
    s.place("Anna"); s.drafts()
    return s

async def main(s):
    apps = s.world.apps
    bill = apps["billing"]
    tries = []
    def counting(db, p, h=bill.state.handlers["place.saved"]):
        tries.append(1); h(db, p)
    handlers = {**bill.state.handlers, "place.saved": counting}
    bus = events.NatsBus(URL)
    task = asyncio.create_task(events.run_consumer(bill.state.sessions, bus, "billing", handlers))
    async def relay():
        for name in ("school", "identity"):
            await events.relay_once(apps[name].state.sessions, bus)
    s.place("Anna", course="choir", start="16:00"); await relay()
    await asyncio.sleep(7)
    print("after 7 s: place.saved attempts =", len(tries))
    s.director.put(f"/setup/years/{s.year['id']}/prices",
                   {"price_group": "choir", "minutes": 45, "amount": 3000})
    s.office.post("/families", {"name": "Newcomer", "parents": [{"name": "N", "email": "n@example.test"}],
        "students": [{"first_name": "Nia", "last_name": "N", "birth_date": "2016-01-01"}]})
    await relay()
    print("price set and a new family added, both published to NATS")
    await asyncio.sleep(25)
    print("after 32 s: place.saved attempts =", len(tries))
    with bill.state.sessions() as db:
        print("billing has choir price:", bool(db.scalar(select(Price).where(Price.price_group == "choir"))))
        print("billing has family Newcomer:", bool(db.scalar(select(Family).where(Family.name == "Newcomer"))))
    info = await bus._js.consumer_info("EVENTS", "billing")
    print("NATS consumer: ack_pending =", info.num_ack_pending, " waiting undelivered =", info.num_pending,
          " redelivered =", info.num_redelivered)
    task.cancel(); await bus.close()

asyncio.run(main(setup()))
