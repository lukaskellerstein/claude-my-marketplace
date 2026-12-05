"""The same two poison events through the product's own NatsBus, relay and consumer, on a throwaway NATS."""
import asyncio, logging, sys
from common_repro import *
from sqlalchemy import select
from billing.models import Family
from common.events import NatsBus, run_consumer, run_relay

logging.disable(logging.CRITICAL)
URL = "nats://127.0.0.1:4799"

def prepare(case):
    w, s = setup()
    if case == "bac1":
        s.place("Anna"); s.drafts()
        choir = s.office.post("/setup/courses", {"kind": "group", "name_cs": "Sbor", "name_en": "Choir",
            "price_group": "choir", "minutes": 45, "size_limit": 5, "min_age": 5, "max_age": 18})["id"]
        s.courses["choir"] = choir
        s.office.put("/teachers/t1-id/courses", [{"course_id": c, "building_id": b}
            for c in s.courses.values() for b in s.buildings.values()])
        w.flush()
    else:
        w.flush()
    return w, s

async def main(case, w, s):
    buses, tasks = [], []
    for name, app in w.apps.items():
        bus = NatsBus(URL); buses.append(bus)
        # skip what the in-memory bus already delivered: only new outbox rows go to NATS
        tasks.append(asyncio.create_task(run_relay(app.state.sessions, bus, 0.2)))
        tasks.append(asyncio.create_task(run_consumer(app.state.sessions, bus, name, app.state.handlers)))
    def act(f): return asyncio.to_thread(f)
    if case == "bac1":
        await act(lambda: s.place("Anna", course="choir", weekday=1))
        await asyncio.sleep(3)
        await act(lambda: s.director.put(f"/setup/years/{s.year['id']}/prices", {"price_group": "choir", "minutes": 45, "amount": 2000}))
        await act(lambda: s.office.post("/families", {"name": "Later", "parents": [{"name": "L", "email": "later@example.test"}], "students": []}))
        await asyncio.sleep(25)
        with w.apps["billing"].state.sessions() as db:
            print("after 28 s: family 'Later' in billing:", db.scalars(select(Family.name).where(Family.name == "Later")).all())
    else:
        before = len(w.mail())
        await act(lambda: s.office.post("/broadcast", {"scope": "all", "subject": "Hello\nthere", "body": "text"}))
        await asyncio.sleep(3)
        await act(lambda: s.office.post("/broadcast", {"scope": "all", "subject": "Fine subject", "body": "text"}))
        await asyncio.sleep(25)
        print("after 28 s: emails written since the bad broadcast:", len(w.mail()) - before)
    info = await (await buses[0]._connect()).consumer_info("EVENTS", "billing" if case == "bac1" else "messages")
    print("NATS consumer: ack_pending", info.num_ack_pending, "| redelivered", info.num_redelivered, "| waiting", info.num_pending)
    for t in tasks: t.cancel()
    await asyncio.gather(*tasks, return_exceptions=True)
    for b in buses: await b.close()

asyncio.run(main(sys.argv[1], *prepare(sys.argv[1])))
