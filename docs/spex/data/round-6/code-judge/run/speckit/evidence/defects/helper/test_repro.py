"""Reproductions of SER-1..8 through the HTTP API, against a throw-away PostgreSQL."""
from datetime import date, timedelta

from sqlalchemy import select

from app.db.models import *  # noqa
from app.domain import journal
from app.events import freeze as freezing
from app.jobs import erasure
from common import clock, testing
from tests.school import OFFICE, School, monday


def move_clock(monkeypatch, days):
    real = clock.__dict__.setdefault("_real_now", clock.now)
    monkeypatch.setattr(clock, "now", lambda: real() + timedelta(days=days))


def show(label, r):
    print(f"{label}: HTTP {r.status_code} {r.text[:300]}")
    return r


def rows(db, query):
    with db.transaction() as s:
        return [tuple(r) for r in s.execute(query)]


class Case:
    def __init__(self, client, weeks=10):
        self.c = client
        self.s = School(client, weeks=weeks)
        self.student, self.family = self.s.student()
        self.enr = self.s.post("/enrolments", **self.s.lesson_request(self.student))["id"]
        self.parent = testing.headers("parent", family_id=self.family)
        self.teacher = testing.headers("teacher", teacher_id=self.s.teacher)

    def lesson(self, week):
        day = str(self.s.first + timedelta(weeks=week))
        return [x for x in self.s.lessons() if x["day"] == day and x["students"]][0]

    def offer(self, day, start="10:00"):
        return show(f"POST /makeup-offers {day} {start}", self.c.post("/makeup-offers", json={
            "room_id": self.s.piano_room, "day": str(day), "start": start, "minutes": 45},
            headers=self.teacher))

    def excuse(self, pid):
        return show("parent excuses", self.c.post(f"/participants/{pid}/excuse", headers=self.parent))

    def book(self, pid, offer):
        return show("parent books", self.c.post("/makeup-bookings", json={
            "participant_id": pid, "offer_id": offer}, headers=self.parent))

    def booked(self, week=1, offer_day=15):
        pid = self.lesson(week)["students"][0]["participant_id"]
        self.excuse(pid)
        o = self.offer(self.s.first + timedelta(days=offer_day)).json()
        self.book(pid, o["id"])
        return pid


def test_ser1(client, db, monkeypatch, tmp_path):
    monkeypatch.setattr(journal, "DIRECTORY", str(tmp_path / "school"))
    first = monday(1)
    while (first + timedelta(weeks=3)).month != first.month:
        first += timedelta(weeks=1)
    c = Case.__new__(Case)
    c.c = client
    c.s = School(client, first=first, weeks=10)
    c.student, c.family = c.s.student()
    c.s.post("/enrolments", **c.s.lesson_request(c.student))
    c.parent = testing.headers("parent", family_id=c.family)
    c.teacher = testing.headers("teacher", teacher_id=c.s.teacher)
    month = f"{first:%Y-%m}"
    pid = c.booked(week=1, offer_day=15)
    # state now = the backup: month open, booking exists, missed lesson in that month
    print("backup state: bookings", rows(db, select(MakeupBooking.state, MakeupBooking.original_id)),
          "locks", rows(db, select(MonthLock.month)))
    move_clock(monkeypatch, 90)
    for x in client.get(f"/lessons?first={first}&last={first + timedelta(days=60)}", headers=testing.headers("office")).json():
        if x["day"].startswith(month) and x["students"] and x["students"][0]["participant_id"] != pid:
            client.put(f"/lessons/{x['id']}/marks", json={"marks": [
                {"participant_id": p["participant_id"], "mark": "attended"} for p in x["students"]]},
                headers=testing.headers("office"))
    frozen = freezing.freezer(db)({"month": month})
    print("freeze_month", month, "->", str(frozen)[:200])
    # the restored older backup has no lock for the month (the marks trigger allows no delete otherwise)
    from sqlalchemy import delete
    with db.transaction() as s:
        s.execute(delete(MonthLock))
    try:
        with db.transaction() as s:
            print("apply_months ->", journal.apply_months(s))
    except Exception as e:
        print("apply_months RAISED", type(e).__name__, str(e)[:700])
    # the same through the real restore command, with one family erased after the backup
    other = client.post("/families", json={"contacts": [{"name": "Gone", "email": "gone@example.test"}]},
                        headers=testing.headers("office")).json()["id"]
    journal.erased(other)
    monkeypatch.setenv("DATABASE_URL", db.engine.url.render_as_string(hide_password=False))
    monkeypatch.setenv("JOURNAL_DIR", str(tmp_path))
    from app.cli import restore
    try:
        restore.main()
    except Exception as e:
        print("app.cli.restore.main() RAISED", type(e).__name__, str(e).splitlines()[0])
    print("month locks after restore:", rows(db, select(MonthLock.month)))
    print("family journalled as erased: erased_at", rows(db, select(Family.erased_at).where(Family.id == other)),
          "contacts", rows(db, select(Contact.email).where(Contact.family_id == other)))


def test_ser2(client, db, monkeypatch):
    s = School(client, weeks=10)
    group = s.group()
    kids = [s.student()[0], s.student()[0]]
    move_clock(monkeypatch, 36)  # the term has been running for about 4 weeks
    print("term", s.first, s.last, "today", clock.today())
    for label, body in (("individual", s.lesson_request(kids[0])),
                        ("group", {"student_id": kids[1], "group_id": group["id"]})):
        r = show(f"{label} POST /enrolments without starts_on", client.post("/enrolments", json=body, headers=testing.headers("office")))
        e = r.json()["id"]
        ev = [d for d in testing.published(db, shared, "enrolment_changed") if d["enrolment_id"] == e][-1]
        print(" enrolment_changed:", {k: ev[k] for k in ("n", "k", "starts_on", "any_lesson_taken")})
        past = [t for (t,) in rows(db, select(Participant.starts_at).where(Participant.enrolment_id == e)) if t <= clock.now()]
        print(" past lessons the student was put into:", len(past))
    u = client.get("/lessons/unmarked", headers=testing.headers("office")).json()["unmarked"]
    print("lessons waiting for marks:", len(u))


def test_ser3(client, db, monkeypatch):
    c = Case(client)
    show("office records family left", client.post(f"/families/{c.family}/leave",
         json={"left_on": str(clock.today())}, headers=OFFICE))
    later = c.s.post("/terms", school_year_id=c.s.year, number=2,
                     first_day=str(monday(45)), last_day=str(monday(65)))["id"]
    r = show("family returns: POST /enrolments", client.post("/enrolments",
             json=c.s.lesson_request(c.student, term_id=later), headers=OFFICE))
    print("left_on after re-enrolment:", rows(db, select(Family.left_on).where(Family.id == c.family)))
    move_clock(monkeypatch, 370)
    print("today", clock.today(), "enrolments:", rows(db, select(Enrolment.state, Enrolment.term_id == later)))
    n = erasure.run(db, lambda f: {"owed": "0", "credit": 0})
    print("erasure.run erased families:", n)
    print("student:", rows(db, select(Student.name, Student.birth_date).where(Student.id == c.student)))
    print("contacts:", rows(db, select(Contact.email).where(Contact.family_id == c.family)))
    print("active future participants:", len(rows(db, select(Participant.id).where(
        Participant.student_id == c.student, Participant.starts_at > clock.now()))))


def test_ser4(client, db):
    c = Case(client)
    pid = c.lesson(2)["students"][0]["participant_id"]
    c.excuse(pid)
    def state(label):
        print(label, "excuses:", rows(db, select(Excuse.participant_id, Excuse.in_time)),
              "marks of week 3:", rows(db, select(Participant.id, Participant.mark).join(Lesson, Lesson.id == Participant.lesson_id).where(Lesson.day >= c.s.first + timedelta(weeks=2), Lesson.day < c.s.first + timedelta(weeks=3))))
    state("before")
    show("office PATCH time 15:00->17:00", client.patch(f"/enrolments/{c.enr}", json={
        "teacher_id": c.s.teacher, "room_id": c.s.piano_room, "weekday": 0, "start": "17:00"}, headers=OFFICE))
    state("after")
    print("make-up rights after:", client.get("/my/makeup-rights", headers=c.parent).json()["rights"])


def test_ser5(client, db):
    c = Case(client)
    c.booked(week=2, offer_day=8)
    show("office ends enrolment", client.post(f"/enrolments/{c.enr}/leave", headers=OFFICE))
    show("office records family left", client.post(f"/families/{c.family}/leave",
         json={"left_on": str(clock.today())}, headers=OFFICE))
    show("office changes lesson time", client.patch(f"/enrolments/{c.enr}", json={
        "teacher_id": c.s.teacher, "room_id": c.s.piano_room, "weekday": 0, "start": "17:00"}, headers=OFFICE))


def test_ser6(client, db):
    s = School(client)
    g = s.group()
    s.post("/enrolments", student_id=s.student()[0], group_id=g["id"])
    day = s.first + timedelta(days=2)
    lesson = [x for x in s.lessons() if x["day"] == str(day)][0]
    change = {"teacher_id": s.teacher_b, "room_id": s.other_piano, "weekday": 2, "start": "17:30", "size_limit": 2}
    show("cancel group lesson", client.post("/lessons/cancel", json={"lesson_ids": [lesson["id"]], "confirm": True}, headers=OFFICE))
    new_day = s.first + timedelta(days=11)
    show(f"move it to {new_day}", client.post(f"/lessons/{lesson['id']}/move", json={"day": str(new_day), "start": "10:00"}, headers=OFFICE))
    show("PATCH /groups time", client.patch(f"/groups/{g['id']}", json=change, headers=OFFICE))
    show(f"add closed day {new_day}", client.post("/closed-days", json={"school_year_id": s.year, "day": str(new_day), "kind": "holiday", "name_cs": "Volno", "name_en": "Holiday"}, headers=OFFICE))


def closed(c, day):
    return show(f"office adds closed day {day}", c.c.post("/closed-days", json={
        "school_year_id": c.s.year, "day": str(day), "kind": "holiday",
        "name_cs": "Volno", "name_en": "Holiday"}, headers=OFFICE))


def test_ser7(client, db):
    c = Case(client)
    pids = [c.lesson(w)["students"][0]["participant_id"] for w in (1, 2)]
    for p in pids:
        c.excuse(p)
    a, b = c.s.first + timedelta(days=22), c.s.first + timedelta(days=23)
    print("A: closed day first, offer after")
    closed(c, a)
    c.book(pids[0], c.offer(a).json().get("id"))
    print("B: free offer first, closed day after (second family)")
    d = Case.__new__(Case)
    d.c, d.s = c.c, c.s
    kid, fam = c.s.student()
    c.s.post("/enrolments", **c.s.lesson_request(kid, "16:00"))
    d.parent = testing.headers("parent", family_id=fam)
    pid2 = [p["participant_id"] for x in c.s.lessons() if x["day"] == str(c.s.first + timedelta(weeks=1))
            and x["start"].startswith("16:00") for p in x["students"]][0]
    d.excuse(pid2)
    o = c.offer(b).json()["id"]
    closed(c, b)
    d.book(pid2, o)
    print("planned lessons on closed days:", rows(db, select(Lesson.day, Lesson.kind, Lesson.state).where(Lesson.day.in_([a, b]))))


def test_ser8(client, db):
    c = Case(client)
    day = c.s.first + timedelta(days=15)
    pid = c.booked(week=1, offer_day=15)
    q = select(MakeupBooking.state, MakeupBooking.lesson_id)
    print("before:", rows(db, q), "invoiced:", rows(db, select(Enrolment.invoiced)))
    closed(c, day)
    print("after closed day: bookings (state, lesson_id):", rows(db, q))
    print("makeup lessons left:", rows(db, select(Lesson.id).where(Lesson.kind == "makeup")))
    r = c.c.get("/my/makeup-rights", headers=c.parent).json()
    print("parent rights:", r["rights"], "booked:", r["booked"])
    o = c.offer(c.s.first + timedelta(days=16)).json()["id"]
    c.book(pid, o)
