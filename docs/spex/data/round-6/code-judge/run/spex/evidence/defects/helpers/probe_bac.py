"""Probes for BAC-1..4: the real apps and migrations through the tree's own test harness."""
from sqlalchemy import select
from test_004_timetable import at
from test_006_joining import Joining
from test_008_attendance import mark
from test_010_invoices import Billing
from test_012_instruments import add, give_back, rented
from test_013_teachers_pay import Pay

from songthrush.identity.models import Account
from songthrush.school.models import Application, Family, Student


def show(*a):
    print(*a, flush=True)


def jobs(world, service):
    app = world.app(service)
    for job in app.state.jobs:
        with app.state.sessions.begin() as db:
            job(db)


def test_bac1(world, monkeypatch):
    s = Joining(world)
    s.monkeypatch = monkeypatch
    a = s.applied()  # applied now, through the public form
    mail = "mala@example.com"

    def state(label):
        world.deliver("identity", "billing", "messages", source="school")
        with world.db("school") as db:
            fam = db.scalar(select(Family).where(Family.email == mail))
            kids = list(db.scalars(select(Student.name).where(Student.name == "Eva Malá")))
            wishes = [(x.status, x.created_at) for x in db.scalars(select(Application))]
        with world.db("identity") as db:
            acc = list(db.scalars(select(Account.email).where(Account.email == mail)))
        show(f"{label}: family={bool(fam)} children={kids} applications={wishes} account={acc}")

    state("after apply")
    r = s.offer(a)
    show("POST offer ->", r.status_code)
    jobs(world, "school")
    state("offered, after hourly jobs (control)")
    parent = s.sign_in_parent(mail)
    parent = at(world, "school", parent)
    r = s.answer(parent, a, "decline")
    show("parent POST decline ->", r.status_code)
    state("declined, before jobs")
    jobs(world, "school")
    state("declined, after hourly jobs")
    r = s.act(a, "reopen")
    show("office POST reopen ->", r.status_code, r.json())


def test_bac2(world, monkeypatch):
    b = Billing(world, monkeypatch)
    b.solo()
    rental = rented(b, add(b, "V-1"), b.anna)
    show("return ->", give_back(b, rental).status_code, "(no term invoices sent yet)")
    b.arrive()
    show("invoices:", b.invoices())
    show("GET deposits:", b.office.get("/api/billing/deposits").json())
    show("POST deposits/paid ->", b.office.post(f"/api/billing/deposits/{rental}/paid").status_code)
    b.send()
    for i in b.invoices(b.anna):
        show("after send: invoice", i["number"], i["state"], "total", i["total"],
             [(x["kind"], x["amount"]) for x in i["lines"]])
    show("GET deposits after send:", b.office.get("/api/billing/deposits").json())


def test_bac3(world, monkeypatch):
    b = Billing(world, monkeypatch)
    violin = b.solo()
    b.send()
    [inv] = b.invoices()
    show("invoice:", inv["number"], inv["state"], "total", inv["total"], "(never paid)")
    b.now_is("2030-09-01T10:00")
    lesson = b.lesson_on(violin, "2030-09-02")
    from songthrush.school.models import Lesson
    n = b.cancel("2030-09-02", "2030-09-02")
    show("office cancels lessons on 2030-09-02:", n, "id", lesson["id"])
    b.now_is("2031-02-05T10:00")  # term 1 over, never made up
    # the family leaves
    [fam] = [f for f in b.api.get("/api/school/families").json() if f["email"] == "novak@example.com"]
    body = {k: fam[k] for k in ("email", "name", "phone", "language", "students")}
    r = b.api.put(f"/api/school/families/{fam['id']}", json={**body, "left_on": "2031-02-05"})
    show("PUT family left_on ->", r.status_code)
    b.jobs()
    [inv] = b.invoices()
    show("invoice now:", inv["number"], inv["state"], "total", inv["total"],
         {k: inv[k] for k in inv if "paid" in k or "owed" in k or "left" in k})
    show("GET /api/billing/money-back:", b.office.get("/api/billing/money-back").json())
    due = b.office.get("/api/billing/money-back").json()
    if due:
        r = b.office.post(f"/api/billing/money-back/{due[0]['family_id']}/paid",
                          json={"amount": due[0]["amount"]})
        show("office marks it paid back ->", r.status_code)
        [inv] = b.invoices()
        show("invoice still:", inv["state"], "total", inv["total"])


def test_bac4(world, monkeypatch):
    s = Pay(world, monkeypatch)
    from songthrush.billing.sample import load as load_prices
    with world.db("billing") as db:
        load_prices(db)
    prices = at(world, "billing", world.login("reditel@example.com")).put(
        "/api/billing/prices/2030", json={"prices": {"individual-30": 5400, "individual-45": 7800,
                                                     "ensemble": 2400}})
    show("prices ->", prices.status_code)
    s.solo()
    s.now_is("2030-08-20T10:00")
    show("send term 1 ->", s.api.post("/api/school/term-invoices",
                                      json={"year": 2030, "term": 1}).status_code)
    s.arrive()
    s.now_is("2030-10-14T09:00")
    s.mark_all()
    show("close September ->", s.close(9).status_code)
    s.arrive()
    new = s.planned([s.cyril], start="17:00")  # no starts_on
    show("today 2030-10-14; new lesson students:", new["students"])
    dates = [str(d) for d in s.dates(new)]
    past = [d for d in dates if d < "2030-10-14"]
    show("dated lessons:", len(dates), "| before today:", past)
    teacher = s.teaching()
    lesson = s.lesson_on(new, past[0])
    r = mark(teacher, lesson, (s.cyril, "attended", ""))
    show(f"teacher marks {past[0]} ({lesson['status']}) ->", r.status_code, r.json())
    s.arrive()
    money = at(world, "billing", world.login("reditel@example.com"))
    for i in money.get("/api/billing/invoices").json():
        for x in i["lines"]:
            if x["student_id"] == s.cyril:
                show("invoice line:", i["number"], x["kind"], x["amount"],
                     "charged", x.get("lessons_charged"), "of", x.get("lessons_total"))
