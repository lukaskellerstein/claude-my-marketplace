from datetime import timedelta
from sqlalchemy import delete, select, text
from app.db.models import MonthLock, Participant
from app.domain import journal
from app.events import freeze as freezing
from common import clock, testing
from tests.integration.test_makeup_booking import Case

def test_s5_2(client, db, monkeypatch):
    case = Case(client, db)
    offer = case.offer().json()
    booked = case.book(0, offer["id"])
    print("makeup booking:", booked.status_code, booked.text[:200])
    school = case.school
    month = f"{school.first.year}-{school.first.month:02d}"
    real = clock.now
    monkeypatch.setattr(clock, "now", lambda: real() + timedelta(days=70))
    office = testing.headers("office")
    listing = client.get(f"/lessons?first={school.first}&last={school.first + timedelta(days=40)}", headers=office).json()
    for lesson in (x for x in listing if x["day"].startswith(month) and x.get("state") != "cancelled"):
        marks = [{"participant_id": s["participant_id"], "mark": "attended"} for s in lesson["students"]]
        if marks:
            client.put(f"/lessons/{lesson['id']}/marks", json={"marks": marks}, headers=office)
    freeze = freezing.freezer(db)
    freeze({"month": month})
    with db.transaction() as session:
        print("makeup_booking rows:", session.execute(text("select count(*) from makeup_booking")).scalar())
        session.execute(delete(MonthLock))
    with db.transaction() as session:
        print("apply_months ->", journal.apply_months(session))
