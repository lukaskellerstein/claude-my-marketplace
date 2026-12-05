from bac_common import *
from collections import Counter
from school_world import D, World, at
from st_school import joining, lessons, models
from st_billing import handlers as bh, invoicing, models as bm

sdb = db("school", models)
bdb = db("billing", bm)
done = set()


def pump():
    with sdb.session() as s:
        rows = [(r.event_id, r.type, r.payload) for r in s.scalars(select(events.Outbox).order_by(events.Outbox.id))]
    for i, t, p in rows:
        if i not in done:
            done.add(i)
            events.dispatch(bdb, bh.HANDLERS, i, t, p)


with sdb.session() as s:
    w = World(s)
    e = w.enrol().id
pump()
with bdb.session() as s:
    invoicing.set_prices(s, w.year.id, {"individual_45": 7800})
    print("invoices sent:", invoicing.send(s, w.t1.id))


def state(label):
    with sdb.session() as s:
        en = s.get(models.Enrolment, e)
        day = s.scalar(select(models.Lesson).where(models.Lesson.date == D(2026, 10, 6)))
        print(label, "school billable/total:", en.billable_lessons, en.total_lessons,
              "| lesson 2026-10-06 state:", day.state, "cancelled_by:", day.cancelled_by,
              "| lesson states:", dict(Counter(s.scalars(select(models.Lesson.state)))))
        print(label, "make-up entitlement:", [lessons.entitlement(s, p, x) for p, x in lessons.participants_of(s, e) if x.date == D(2026, 10, 6)])
    with bdb.session() as s:
        i = s.scalar(select(bm.Invoice))
        b = s.get(bm.Enrolment, e)
        print(label, "billing invoice", i.number, "total", i.total, "| billing billable/total:", b.billable_lessons, b.total_lessons,
              "| refunds:", list(s.scalars(select(bm.Refund))), "| pending lines:", invoicing.pending_lines(s, i.family_id, s.get(bm.Term, w.t1.id)))


state("before break:")
at(D(2026, 9, 10))
c = office(sdb)
call(c, "POST", f"/api/school/years/{w.year.id}/daysoff", json={"name": "director's day", "starts": "2026-10-06", "ends": "2026-10-06"})
pump()
state("after break:")
at(D(2027, 2, 2))  # term 1 is over: money back is decided now
with sdb.session() as s:
    lessons.run_refunds(s)
    print("refund.due events after term end:", len(list(s.scalars(select(events.Outbox).where(events.Outbox.type == "refund.due")))))
pump()
state("after term end:")
