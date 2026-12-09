from datetime import date
from sqlalchemy import select
from billed import Billed
from billing.models import Credit, Invoice, Place

def show(world, tag):
    with world.apps["billing"].state.sessions() as s:
        print(tag, "invoices:", [(i.kind, i.status, i.total) for i in s.scalars(select(Invoice).order_by(Invoice.kind))],
              "| credit.invoice_id set:", [bool(c.invoice_id) for c in s.scalars(select(Credit))])

def test_s13(world):
    world.at("2026-08-18T09:00")
    school = Billed(world).build()
    school.place("Anna"); school.drafts(); school.send()
    with world.apps["billing"].state.sessions.begin() as s:
        # a lesson credit whose place has no price (other school year)
        s.add(Place(id="old", student_id="x", student_name="X", family_id=school.families["Anna"], term_id="oldterm",
                    year_id="oldyear", course_id="c", course_cs="Houslich", course_en="Violin", price_group="individual",
                    minutes=45, total_lessons=10, lessons=10, status="ended"))
        s.add(Credit(id="a-manual", family_id=school.families["Anna"], kind="manual", amount=500, reason="gift", lesson_date=date(2026, 5, 1)))
        s.add(Credit(id="cr1", family_id=school.families["Anna"], kind="lesson", place_id="old", lesson_date=date(2026, 6, 1)))
    show(world, "before new place:")
    # a new, priced place (theory) arrives for the family that already has its term invoice
    school.office.post("/places", {"student_id": school.students["Anna"], "start_date": "2026-09-01",
                                   "slot": school.slot(course="theory", room="hall", weekday=2)})
    world.flush()
    show(world, "after new place: ")
