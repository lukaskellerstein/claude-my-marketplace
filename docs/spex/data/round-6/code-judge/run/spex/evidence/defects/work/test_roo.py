"""Each test prints what happens. It asserts nothing about the defect itself."""

from sqlalchemy import select
from test_004_timetable import MONDAY, TUESDAY, at
from test_005_messages import emails, texts
from test_006_joining import Joining
from test_008_attendance import Term, mark, marks_in
from test_010_invoices import Billing, lines

from songthrush.common.models import OutboxEvent
from songthrush.school.models import Application, Family, LessonStudent


def jobs(world):
    app = world.app("school")
    for job in app.state.jobs:
        with app.state.sessions.begin() as db:
            job(db)


def test_roo1(world):
    school = Joining(world)
    eva = school.applied()
    r = school.offer(eva)
    print("offer", r.status_code, r.json()["status"])
    parent = school.sign_in_parent("mala@example.com")
    print("decline", school.answer(parent, eva, "decline").status_code)
    print("applications", [(a["student"]["name"], a["status"]) for a in school.applications()])
    with world.db("school") as db:
        print("jobs", [f"{j.__module__}.{j.__name__}" for j in world.app("school").state.jobs])
    jobs(world)
    print("after the hourly jobs, same day:")
    print("applications", [(a["student"]["name"], a["status"]) for a in school.applications()])
    print("families", [f["email"] for f in school.api.get("/api/school/families").json()])
    print("reopen", school.act(eva, "reopen").status_code)
    with world.db("school") as db:
        print("events", [(e.subject, e.payload) for e in db.scalars(select(OutboxEvent))
                         if "family" in e.subject.lower()])
    world.deliver("identity", "messages", source="school")
    print("parent session now", parent.get("/api/school/my/family").status_code)
    link = world.client().post("/api/identity/parent-link", json={"email": "mala@example.com"})
    print("link request", link.status_code, "mails queued",
          [e.payload.get("to") for e in world.deliver()])


def test_roo2(world, monkeypatch):
    b = Billing(world, monkeypatch)
    first = b.solo()
    second = b.planned([b.anna], term=2)
    print("send term 1", b.send(1))
    b.now_is("2030-09-05T10:00")
    print("cancelled lessons", b.cancel("2030-09-09", "2030-09-09"))
    b.now_is("2031-01-20T10:00")
    print("2031-01-20 send term 2", b.send(2))
    for i in b.invoices():
        print("  invoice", i["number"], lines(i))
    b.now_is("2031-02-02T10:00")
    b.jobs()
    print("2031-02-02 after the hourly jobs")
    print(" school money back", b.api.get("/api/school/money-back").json())
    for i in b.invoices():
        print("  invoice", i["number"], lines(i))
    print(" billing money-back to pay by bank", b.office.get("/api/billing/money-back").json())
    print("send term 2 again", b.api.post("/api/school/term-invoices",
                                          json={"year": 2030, "term": 2}).json())
    for i in b.invoices():
        print("  invoice", i["number"], lines(i))


def test_roo3(world, monkeypatch):
    t = Term(world, monkeypatch)
    violin = t.solo()
    t.now_is("2030-09-02T18:00")
    lesson = t.lesson_on(violin, "2030-09-02")
    teacher = t.teaching()
    print("mark attended", mark(teacher, lesson, (t.anna, "attended", "")).status_code)
    print("before", t.lesson_on(violin, "2030-09-02")["status"], marks_in(teacher, lesson))
    before = len(emails(world, "novak@example.com")) if False else None
    print("office cancels that day: lessons cancelled =", t.cancel("2030-09-02", "2030-09-02"))
    print("after", t.lesson_on(violin, "2030-09-02")["status"], marks_in(t.teaching(), lesson))
    with world.db("school") as db:
        for e in db.scalars(select(OutboxEvent)):
            print(" event", e.subject, e.payload.get("kind"), e.payload.get("data"))


def test_roo4_weekday(world, monkeypatch):
    t = Term(world, monkeypatch)
    violin = t.solo()
    t.now_is("2030-09-09T18:00")
    rows = t.api.get(f"/api/school/timetable/{violin['id']}/lessons").json()
    print("before", [(r["id"], r["date"], r["start"], r["status"]) for r in rows[:3]])
    body = t.lesson([t.anna], weekday=TUESDAY)
    r = t.api.put(f"/api/school/timetable/{violin['id']}", json=body)
    print("2030-09-09 18:00 office changes weekday to Tuesday:", r.status_code)
    rows = t.api.get(f"/api/school/timetable/{violin['id']}/lessons").json()
    print("after", [(r["id"], r["date"], r["start"], r["status"]) for r in rows[:3]])


def test_roo4_teacher(world, monkeypatch):
    t = Term(world, monkeypatch)
    violin = t.solo()
    t.now_is("2030-09-09T18:00")
    lesson = t.lesson_on(violin, "2030-09-09")
    body = t.lesson([t.anna], teacher_id=t.other)
    r = t.api.put(f"/api/school/timetable/{violin['id']}", json=body)
    print("2030-09-09 18:00 office changes teacher:", r.status_code, r.text[:200])
    old, new = t.teaching(), t.teaching("druhy@example.com")
    for name, who in (("teacher who held it", old), ("new teacher", new)):
        ids = [x["id"] for x in who.get("/api/school/my/lessons").json()]
        print(name, "sees today's lesson:", lesson["id"] in ids,
              "| mark attended ->", mark(who, lesson, (t.anna, "attended", "")).status_code)


def test_roo5(world, monkeypatch):
    t = Term(world, monkeypatch)
    group = t.ensemble()
    t.now_is("2030-09-02T10:00")
    print("cancelled", t.cancel("2030-09-09", "2030-09-09"))
    body = t.lesson([t.cyril, t.dana, t.anna], group_id=t.group, room_id=t.piano_room,
                    start="16:00")
    r = t.api.put(f"/api/school/timetable/{group['id']}", json=body)
    print("add Anna to the group:", r.status_code, r.text[:200])
    lesson = t.lesson_on(group, "2030-09-09")
    with world.db("school") as db:
        rows = db.scalars(select(LessonStudent).where(LessonStudent.lesson_id == lesson["id"]))
        print("lesson", lesson["date"], lesson["status"], "rows (student, mark):",
              [(x.student_id, x.mark) for x in rows], "anna =", t.anna)
    # mark every other past lesson, so that only the cancelled one can be unmarked
    t.now_is("2030-10-02T10:00")
    teacher = t.teaching()
    for day in ("2030-09-02", "2030-09-16", "2030-09-23", "2030-09-30"):
        held = t.lesson_on(group, day)
        with world.db("school") as db:
            ids = [x.student_id for x in db.scalars(
                select(LessonStudent).where(LessonStudent.lesson_id == held["id"]))]
        m = mark(teacher, held, *[(s, "attended", "") for s in ids])
        assert m.status_code == 200, m.text
    r = t.api.post("/api/school/months/2030/9/close")
    print("close September:", r.status_code, r.text)
    world.deliver("identity", "messages", source="school")
    for who in ("novak@example.com", "smith@example.com"):
        import email
        from email import policy
        found = []
        for p in sorted((world.outbox / "email").glob("*.eml")):
            m = email.message_from_bytes(p.read_bytes(), policy=policy.default)
            if m["To"] == who:
                found.append(m["Subject"])
        print("emails to", who, found)
