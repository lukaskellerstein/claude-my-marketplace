from datetime import timedelta
from sqlalchemy import select

from app.db.models import MakeupBooking, MakeupOffer, Lesson
from tests.integration.test_makeup_booking import Case
from tests.school import OFFICE


def test_closed_day_over_makeup(client, db):
    case = Case(client, db)
    offer = case.offer().json()["id"]
    booked = case.book(0, offer)
    assert booked.status_code == 201
    day = case.school.first + timedelta(days=8)
    print("makeup lessons before:", [x["day"] for x in case.school.lessons() if x["kind"] == "makeup"])
    r = client.post("/closed-days", json={"school_year_id": case.school.year, "day": str(day), "kind": "holiday", "name_cs": "Volno", "name_en": "Holiday"}, headers=OFFICE)
    print("closed day POST ->", r.status_code)
    print("makeup lessons after:", [x["day"] for x in case.school.lessons() if x["kind"] == "makeup"])
    with db.transaction() as s:
        for b in s.scalars(select(MakeupBooking)):
            print("booking: state=%s lesson_id=%s" % (b.state, b.lesson_id))
        for o in s.scalars(select(MakeupOffer)):
            print("offer: state=%s" % o.state)
    c = client.post(f"/makeup-bookings/{booked.json()['id']}/cancel", headers=case.parents[0])
    print("parent cancel ->", c.status_code, c.text)
    print("rights after:", case.rights(0)["rights"])
