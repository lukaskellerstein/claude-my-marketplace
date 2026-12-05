"""Reproductions of BAC-1..5 through the real API routes (tests/world.py: SQLite, in process)."""
from datetime import date

from school import DIRECTOR, FRI, MON, OFFICE, THU, TUE, WED, School


def slot_of(s, child):
    rows = s.w.call(OFFICE, "GET", "school", f"/office/timetable?term_id={s.term1}")
    return next(x for x in rows if any(st["child_id"] == child for st in x["students"]))


def mine(s, child, first="2026-09-01", last="2027-01-31"):
    return [x for x in s.lessons(first, last) if any(st["child_id"] == child for st in x["students"])]


def test_bac1(tmp_path, monkeypatch):
    s = School(tmp_path, monkeypatch)
    parent, child = s.enrol(MON, "14:00")
    s.w.at(date(2026, 9, 2))
    lesson = s.lesson_of(child, "2026-09-14")
    print("excuse:", s.post(f"/family/lessons/{lesson['id']}/excuse", {"child_id": child}, user=parent))
    print("make-up rights before:", s.portal(parent)["makeup_rights"])
    print("lesson before:", s.lesson_of(child, "2026-09-14"))
    slot = slot_of(s, child)
    body = {"from_date": "2026-09-07", "teacher_id": s.eva.id, "room_id": s.hall,
            "weekday": MON, "start": "14:00"}
    print("PATCH /office/slots (room only):", s.w.call(OFFICE, "PATCH", "school", f"/office/slots/{slot['id']}", json=body))
    print("lesson after:", s.lesson_of(child, "2026-09-14"))
    print("make-up rights after:", s.portal(parent)["makeup_rights"])


def test_bac2(tmp_path, monkeypatch):
    from school_app import families
    s = School(tmp_path, monkeypatch)
    parent, child = s.enrol(MON, "14:00")
    s.w.at(date(2026, 9, 10))
    s.post(f"/office/families/{parent.family_id}/leave")
    print("family left on 2026-09-10")
    s.w.at(date(2027, 9, 5))
    s.apply(first="Ben")
    show = lambda: [(a["child"] if "child" in a else a.get("first_name"), a["email"], a["status"]) for a in s.applications()]
    print("applications on 2027-09-05:", show())
    s.w.at(date(2027, 9, 10), 3)
    with s.w.use("school") as db:
        families.purge(db, date(2027, 9, 10))
        db.commit()
    s.w.pump()
    print("daily purge run on 2027-09-10")
    print("applications after:", show())
    print("deleted events:", s.w.events_of("school.family.deleted"))


def test_bac3(tmp_path, monkeypatch):
    s = School(tmp_path, monkeypatch)
    parent, child = s.enrol(MON, "14:00")
    s.w.at(date(2026, 9, 2))
    slot = slot_of(s, child)
    show = lambda: [(x["date"], date.fromisoformat(x["date"]).strftime("%a")) for x in mine(s, child, "2026-09-01", "2026-10-20")]
    s.w.call(OFFICE, "PATCH", "school", f"/office/slots/{slot['id']}", json={
        "from_date": "2026-10-05", "teacher_id": s.eva.id, "room_id": s.piano, "weekday": WED, "start": "15:00"})
    print("after PATCH (Monday -> Wednesday from 2026-10-05):", show())
    s.post("/office/breaks", {"school_year": "2026/27", "name": "spring", "start": "2027-03-01", "end": "2027-03-05"})
    print("after adding an unrelated break 2027-03-01..05:", show())


def test_bac4(tmp_path, monkeypatch):
    from billing_app import invoicing
    s = School(tmp_path, monkeypatch)
    parent, anna = s.enrol(MON, "14:00", duration=60)
    _, ben = s.enrol(TUE, "14:00", first="Ben", duration=30)
    s.issue()
    inv = s.invoices(parent)[0]
    print("invoice:", [(x["kind"], x["amount"], x["details"].get("child")) for x in inv["lines"]], "total", inv["total"])
    lessons = mine(s, ben)
    for x in lessons:
        s.post(f"/office/lessons/{x['id']}/cancel", {"by": "teacher", "reason": "ill"})
    print("cancelled by teacher:", len(lessons), "lessons of Ben")
    s.w.at(date(2027, 2, 2))
    with s.w.use("billing") as db:
        owed = invoicing.refunds_owed(db, date(2027, 2, 2))
    rows = owed[parent.family_id]
    paid = sum(x["amount"] for x in inv["lines"] if x["kind"] == "course" and x["details"]["child"].startswith("Ben")) \
        + sum(x["amount"] for x in inv["lines"] if x["kind"] == "discount")
    print("charged for Ben after discount:", paid)
    print("refunds owed: count", len(rows), "each", sorted({r['amount'] for r in rows}), "sum", sum(r["amount"] for r in rows))


def test_bac5(tmp_path, monkeypatch):
    s = School(tmp_path, monkeypatch)
    parent, child = s.enrol(MON, "14:00")

    def state():
        e = s.w.call(parent, "GET", "school", "/export/me")
        st = s.w.call(DIRECTOR, "GET", "school", f"/office/stats?term_id={s.term1}")
        return e, st

    s.w.at(date(2027, 2, 15))
    from school_app import families
    from school_app.models import Family

    def read():
        with s.w.use("school") as db:
            e = families.export(db, db.get(Family, parent.family_id))
            from school_app import stats
            from school_app.models import Term
            o = stats.overview(db, db.get(Term, s.term1))
        return e["enrolments"], [(r["room"], r["booked_minutes"]) for r in o["rooms"] if r["room"] == "Piano"]

    print("term 1 ended 2027-01-31; before leave (enrolments, Piano booked minutes in term 1):", read())
    s.post(f"/office/families/{parent.family_id}/leave")
    print("after POST /office/families/{id}/leave on 2027-02-15:", read())
