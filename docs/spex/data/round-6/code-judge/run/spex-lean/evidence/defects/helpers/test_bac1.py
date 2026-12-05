import asyncio
import logging

import pytest
from billed import Billed
from sqlalchemy import select

from billing.models import Place, Price
from common.events import NatsBus, relay_once, run_consumer


@pytest.fixture
def school(world):
    world.at("2026-08-20T09:00")
    return Billed(world).build()


def test_bac1(school, caplog):
    school.place("Anna")
    school.drafts()
    print("\nbilling drafts:", [(i["status"], i["total"]) for i in school.invoices()])
    ens = school.office.post("/setup/courses", {
        "kind": "group", "name_cs": "Soubor", "name_en": "Ensemble", "price_group": "ensemble",
        "minutes": 45, "size_limit": 5, "min_age": 7, "max_age": 15})["id"]
    school.office.put(f"/teachers/{school.teachers['t2']}/courses",
                      [{"course_id": ens, "building_id": school.buildings["main"]}])
    school.world.flush()
    apps = school.world.apps

    async def run():
        bus = NatsBus("nats://127.0.0.1:4799")

        async def send():
            while await relay_once(apps["school"].state.sessions, bus):
                pass

        # 1. a place whose course has no price yet
        school.place("Anna", course="ensemble" if False else "violin", weekday=1) if False else None
        school.office.post("/places", {"student_id": school.students["Anna"], "slot": {
            "term_id": school.term()["id"], "course_id": ens, "teacher_id": school.teachers["t2"],
            "room_id": school.rooms["hall"], "weekday": 2, "start": "16:00", "minutes": 45}})
        await send()
        # 2. later: another family gets a place, then the office sets the missing price
        school.place("Ben", weekday=3)
        school.director.put(f"/setup/years/{school.year['id']}/prices",
                            {"price_group": "ensemble", "minutes": 45, "amount": 2400})
        await send()
        billing = apps["billing"]
        task = asyncio.create_task(run_consumer(
            billing.state.sessions, bus, "billing", billing.state.handlers))
        for second in (10, 20, 30, 40):
            await asyncio.sleep(10)
            with billing.state.sessions() as s:
                places = [(p.student_name, p.course_en) for p in s.scalars(select(Place))]
                price = [p.amount for p in s.scalars(select(Price).where(
                    Price.price_group == "ensemble"))]
            info = (await (await bus._connect()).consumer_info("EVENTS", "billing"))
            failed = sum("event failed" in r.getMessage() for r in caplog.records)
            print(f"t={second}s failed deliveries={failed} billing places={places} "
                  f"ensemble price={price} pending={info.num_pending} "
                  f"ack_pending={info.num_ack_pending}")
        errors = {str(r.exc_info[1]) for r in caplog.records if r.exc_info}
        print("exceptions:", {type(r.exc_info[1]).__name__ + ": " + str(r.exc_info[1])
                              for r in caplog.records if r.exc_info})
        task.cancel()
        await bus.close()

    with caplog.at_level(logging.ERROR, logger="events"):
        asyncio.run(run())
