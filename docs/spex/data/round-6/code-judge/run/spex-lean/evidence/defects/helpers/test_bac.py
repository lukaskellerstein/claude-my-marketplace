import traceback

import pytest
from billed import Billed
from sqlalchemy import select

from school.models import Lesson, LessonStudent


@pytest.fixture
def school(world):
    world.at("2026-08-20T09:00")
    return Billed(world).build()


def inv(s):
    for i in s.invoices():
        print(" invoice", i["number"], i["kind"], i["status"], "total", i["total"],
              [(x["kind"], x["amount"], x["text_en"]) for x in i["lines"]])


def violin_rental(s, student="Anna"):
    one = s.money.post("/instruments", {"number": "V1", "kind": "violin"})
    s.money.post("/rentals", {"instrument_id": one["id"], "student_id": s.students[student],
                              "term_id": s.term()["id"]})
    s.world.flush()


def test_bac2(school):
    school.siblings()
    school.place("Ema", minutes=30)
    school.drafts(); school.send()
    print("\nterm invoice sent: Ema, 30 min (5400)"); inv(school)
    school.place("Filip", minutes=45, start="16:00")
    school.world.jobs()
    print("after the dearer sibling Filip (7800) joins:"); inv(school)
    print("sum billed", sum(i["total"] for i in school.invoices()),
          "; expected with 10 % off the cheaper child:", 5400 + 7800 - 540)
    print("pay-backs", school.money.get("/pay-backs"))


def test_bac4(school):
    def theory():
        return school.slot(course="theory", room="plain", start="16:00")
    first = school.office.post("/places", {"student_id": school.students["Anna"],
                                           "start_date": "2026-09-01", "slot": theory()})
    sid = first["slot_id"]
    school.office.post("/places", {"student_id": school.students["Ben"], "slot_id": sid})
    full = school.office.post("/places", {"student_id": school.students["Cyril"],
                                          "slot_id": sid}, expect=422)
    print("\nsize_limit 2; third student on the full group:", full)
    school.world.at("2026-09-01T09:00")
    ended = school.office.post(f"/places/{first['id']}/end", {"end_date": "2026-10-05"})
    print("Anna ended:", ended["status"], "end_date", ended["end_date"])
    third = school.office.post("/places", {"student_id": school.students["Cyril"],
                                           "slot_id": sid, "start_date": "2026-09-01"})
    print("Cyril accepted from", third["start_date"], third["status"])
    with school.world.apps["school"].state.sessions() as s:
        for lesson in s.scalars(select(Lesson).where(Lesson.slot_id == sid)
                                .order_by(Lesson.date)).all()[:7]:
            n = len(s.scalars(select(LessonStudent).where(
                LessonStudent.lesson_id == lesson.id)).all())
            print(" lesson", lesson.date, "students:", n)


def test_bac5(school):
    school.place("Anna")
    school.drafts(); school.send()
    [i] = school.invoices()
    short = i["total"] - 100
    csv = ("date;amount;currency;variable_symbol;account_name;message\n"
           f"2026-08-21;{short};CZK;{i['variable_symbol']};P Anna;x\n")
    print("\ninvoice total", i["total"], "; import:", school.money.post("/bank/import", {"content": csv}))
    [r] = school.money.get("/bank/open")
    print("assign settle=true:", school.money.post(f"/bank/{r['id']}/assign",
                                          {"invoice_id": i["id"], "settle": True}))
    school.money.post(f"/invoices/{i['id']}/cancel")
    print("money received:", short)
    print("pay-backs:", [(p["amount"], p["reason"]) for p in school.money.get("/pay-backs")])


def test_bac6(school):
    school.place("Anna")
    school.drafts(); school.send()
    violin_rental(school)
    print("\nafter rental:"); inv(school)
    extra = [i for i in school.invoices() if i["kind"] == "extra"][0]
    school.money.post(f"/invoices/{extra['id']}/cancel")
    school.world.flush()
    print("office cancels the extra invoice:"); inv(school)
    school.place("Anna", weekday=2, minutes=30)
    school.world.flush()
    print("a second place appears later:"); inv(school)
    print("email.requested events:", [(e["to"], e["template"], e["params"]["number"], [a["name"] for a in e.get("attachments", [])]) for e in school.world.events("email.requested")])


def test_bac7(school):
    from test_006_joining import applications
    slot = school.office.post("/slots", school.slot(course="theory", start="16:00"))
    course = school.courses["theory"]
    visitor = school.world.client("school", None)
    visitor.post("/public/apply", {
        "parent_name": "P", "email": "n@example.test", "phone": "+420999", "first_name": "Nela",
        "last_name": "N", "birth_date": "2017-01-01", "course_id": course, "privacy": True},
        expect=201)
    [a] = [x for x in applications(school) if x["student"] == "Nela N"]
    with school.world.apps["school"].state.sessions() as s:
        lesson = s.scalars(select(Lesson).where(Lesson.slot_id == slot["id"])
                           .order_by(Lesson.date)).all()[2]
        lid, day = lesson.id, lesson.date
    r = school.office.post(f"/applications/{a['id']}/trial", {"lesson_id": lid})
    print("\ntrial invited on group lesson", day, "->", r["status"])
    with school.world.apps["school"].state.sessions() as s:
        from school.models import Application
        student = s.get(Application, a["id"]).student_id
    from fastapi.testclient import TestClient
    from common.auth import HEADER, Principal, make_token
    http = TestClient(school.world.apps["school"], raise_server_exceptions=False)
    token = make_token(Principal("office-1", "office", "o@example.test"), "test-secret-test-secret-test-secret-1234")
    res = http.post(f"/applications/{a['id']}/offer", headers={HEADER: token},
                    json={"student_id": student, "slot_id": slot["id"]})
    print("POST /applications/{id}/offer slot_id ->", res.status_code, res.text[:200])
    try:
        school.office.post(f"/applications/{a['id']}/offer", {"student_id": student, "slot_id": slot["id"]})
    except Exception as e:
        print("exception:", type(e).__name__, str(e).split("\n")[0])
