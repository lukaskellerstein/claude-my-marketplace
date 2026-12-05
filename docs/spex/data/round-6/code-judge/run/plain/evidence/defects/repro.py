"""Reproductions of ROO-1..ROO-5, in-process (the tree's own test world). Usage: repro.py ROO-n"""
import sys, tempfile, time
from datetime import date
from pathlib import Path

import pytest
from school import MON, TUE, WED, OFFICE, School
from school_app.main import daily


def run_daily(s, day):
    s.w.at(day)
    with s.w.use("school") as db:   # what `python -m school_app.cli run-daily` calls
        daily(db, day)
        db.commit()
    s.w.pump()


def roo1(s):
    mail = "novak@example.com"
    old = s.apply(mail)
    s.post(f"/office/applications/{old}/waitlist")
    s.post(f"/office/applications/{old}/close")
    s.w.at(date(2027, 10, 1))
    s.w.call(None, "POST", "school", "/public/applications", json={
        "parent_name": "Novak", "email": mail, "phone": "+420 700 000 001", "language": "cs",
        "first_name": "Berta", "last_name": "Test", "birth_date": "2018-03-03", "instrument": "piano", "duration": 30})
    show = lambda: [(a["child"] if "child" in a else a.get("first_name"), a["status"], a["email"]) for a in s.applications()]
    print("date 2027-10-01, applications before run-daily:", show())
    run_daily(s, date(2027, 10, 1))
    print("applications after run-daily:", show())
    print("WRONG if the new pending application (Berta, status new) is gone.")


def roo2(s):
    parent, anna = s.enrol(MON, "14:00")
    s.w.at(date(2026, 9, 4), 10)
    x = s.lesson_of(anna, "2026-09-07")
    print("excuse:", s.post(f"/family/lessons/{x['id']}/excuse", {"child_id": anna}, user=parent))
    def state():
        x = s.lesson_of(anna, "2026-09-07")
        return x["id"], x["students"]
    print("lesson 2026-09-07 before:", state())
    slot = s.w.call(OFFICE, "GET", "school", f"/office/timetable?term_id={s.term1}")[0]["id"]
    s.w.call(OFFICE, "PATCH", "school", f"/office/slots/{slot}", json={
        "from_date": "2026-09-04", "teacher_id": s.eva.id, "room_id": s.hall, "weekday": MON, "start": "14:00"})
    print("PATCH slot: only the room changes, from today 2026-09-04")
    print("lesson 2026-09-07 after:", state())
    print("WRONG if the excuse is gone from the new lesson.")

    # a lesson earlier today that is not marked yet
    s.w.at(date(2026, 9, 14), 18)
    before = s.lesson_of(anna, "2026-09-14")["id"]
    s.w.call(OFFICE, "PATCH", "school", f"/office/slots/{slot}", json={
        "from_date": "2026-09-14", "teacher_id": s.eva.id, "room_id": s.piano, "weekday": TUE, "start": "14:00"})
    left = [(x["date"], x["id"] == before) for x in s.lessons("2026-09-14", "2026-09-15")]
    print("18:00 on 2026-09-14, unmarked 14:00 lesson exists; moved to Tuesday from today. Lessons 14-15 Sep after:", left)


def roo3(s):
    parent, anna = s.enrol(MON, "14:00")
    slot = s.w.call(OFFICE, "GET", "school", f"/office/timetable?term_id={s.term1}")[0]["id"]
    dates = lambda: [f"{x['date']} {date.fromisoformat(x['date']):%a}" for x in s.lessons("2026-09-01", "2026-10-16")]
    s.w.call(OFFICE, "PATCH", "school", f"/office/slots/{slot}", json={
        "from_date": "2026-10-01", "teacher_id": s.eva.id, "room_id": s.piano, "weekday": WED, "start": "14:00"})
    print("today", s.w.now.date(), "- slot moved Monday->Wednesday from 2026-10-01. Lessons:", dates())
    s.post("/office/breaks", {"school_year": "2026/27", "name": "spring", "start": "2027-03-01", "end": "2027-03-05"})
    print("after adding an unrelated break in March 2027. Lessons:", dates())
    print("WRONG if the September Mondays turned into Wednesdays.")


def roo4(s):
    from billing_app import invoicing
    parent, anna = s.enrol(MON, "14:00", duration=60)
    s.enrol(TUE, "14:00", first="Ben", duration=30)
    s.issue()
    inv = s.invoices(parent)[0]
    print("invoice lines:", [(x["kind"], x["details"].get("child"), x["amount"], x["details"].get("lessons_total")) for x in inv["lines"]])
    ben = next(x for x in s.lessons("2026-09-08", "2026-09-08"))
    s.w.at(date(2026, 9, 8), 18)
    s.w.call(s.eva, "POST", "school", f"/lessons/{ben['id']}/mark", json={"cancelled": True})
    s.w.at(date(2027, 2, 2))
    with s.w.use("billing") as db:
        owed = invoicing.refunds_owed(db, date(2027, 2, 2))
    for rows in owed.values():
        for r in rows:
            print("money back:", r["details"]["child"], r["amount"])
    line = next(x for x in inv["lines"] if x["kind"] == "course" and x["details"]["child"].startswith("Ben"))
    n = line["details"]["lessons_total"]
    print(f"Ben paid {line['amount']} - 10% = {line['amount'] * 90 // 100} for {n} lessons = {line['amount'] * 90 // 100 // n} per lesson;"
          f" list price per lesson = {line['amount'] // n}")
    print("WRONG if the money back exceeds what was paid for the lesson.")


def roo5(tmp):
    import messages_app.main  # noqa
    from world import World
    from datetime import datetime
    from st_common.auth import User
    from messages_app.models import Attending, Contact

    for families, files in ((1, 1), (10, 1000), (1000, 100000)):  # first one is only a warm-up
        sub = Path(tempfile.mkdtemp(dir=tmp))
        mp = pytest.MonkeyPatch()
        w = World(sub, mp, datetime(2026, 9, 1, 12))
        folder = w.outbox / "email"
        folder.mkdir(parents=True)
        for i in range(files):
            (folder / f"20260101T000000{i:06d}_old-{i}.eml").write_text("x")
        w.use("messages").close()
        from st_common import db as stdb
        with stdb.session() as s:
            for i in range(families):
                cols = {c.name for c in Contact.__table__.columns}
                s.add(Contact(**{k: v for k, v in dict(family_id=f"f{i}", email=f"p{i}@example.com", name=f"P{i}",
                      phone="1", language="cs", preferences={}, left=False).items() if k in cols}))
                cols = {c.name for c in Attending.__table__.columns}
                s.add(Attending(**{k: v for k, v in dict(enrolment_id=f"e{i}", family_id=f"f{i}", teacher_id="t",
                      until=date(2027, 1, 31)).items() if k in cols}))
            s.commit()
        from messages_app import channels
        spent = [0.0]
        real = channels._Folder.write
        def timed(self, key, content):
            t = time.perf_counter(); real(self, key, content); spent[0] += time.perf_counter() - t
        mp.setattr(channels._Folder, "write", timed)
        t = time.perf_counter()
        out = w.call(User("office-1", "office", "Olga"), "POST", "messages", "/office/announcements",
                     json={"audience": {"type": "school"}, "subject_cs": "s", "body_cs": "b"})
        total = time.perf_counter() - t
        print(f"families={families} outbox_files={files} result={out} request={total:.3f}s of which outbox write={spent[0]:.3f}s", flush=True)
        mp.undo()


def test_run(tmp_path, monkeypatch):
    import os
    which = os.environ["WHICH"]
    if which == "ROO-5":
        roo5(tmp_path)
    else:
        globals()[which.replace("-", "").lower()](School(tmp_path, monkeypatch))
