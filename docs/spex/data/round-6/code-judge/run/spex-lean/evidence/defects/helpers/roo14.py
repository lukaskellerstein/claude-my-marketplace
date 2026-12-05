import sys, time
from natsworld import *
from billing import models as bm
from sqlalchemy import select

def roo1():
    w = new_world(NatsWorld); w.at("2026-08-18T09:00")
    s = Billed(w)
    director = s.director
    s.director = w.client("school", "director")
    real_put = s.director.put
    s.director.put = lambda path, body=None, **kw: None if (
        path.endswith("/prices") and body["price_group"] == "individual" and body["minutes"] == 45
    ) else real_put(path, body, **kw)
    s.build(); s.siblings(); w.flush()
    billing = w.apps["billing"].state.sessions
    def copies():
        with billing() as db:
            return {"prices(minutes,group)": sorted((p.minutes, p.price_group) for p in db.scalars(select(bm.Price))),
                    "places": sorted((p.student_name, p.minutes) for p in db.scalars(select(bm.Place)))}
    print("1. no individual 45 min price set. Place Ema (60 min), prepare drafts")
    s.place("Ema", minutes=60); w.flush()
    print("   drafts:", s.money.post("/invoices/drafts", {"term_id": s.term()["id"]}))
    print("2. place Filip (same family) on 45 min")
    s.place("Filip", minutes=45, start="16:00"); w.flush(8)
    print("   billing consumer:", w.consumer("billing"))
    print("3. director adds the missing 45 min price; office also places Anna (other family, 30 min)")
    real_put(f"/setup/years/{s.year['id']}/prices", {"price_group": "individual", "minutes": 45, "amount": 7800})
    s.place("Anna", minutes=30, start="18:00")
    for wait in (20, 40):
        time.sleep(wait)
        print(f"   after {wait} s more: billing consumer:", w.consumer("billing"))
        print("   billing's copies:", copies())
    print("failed deliveries:", len(FAILED)); print(*FAILED[:3], "...", FAILED[-2:], sep="\n")
    print("drafts now:", s.money.post("/invoices/drafts", {"term_id": s.term()["id"]}))

def roo4():
    w = new_world(NatsWorld); w.at("2026-08-18T09:00")
    s = Billed(w).build(); w.flush()
    public = w.client("school", None)
    def apply(first, email):
        return public.post("/public/apply", {"parent_name": "P", "email": email, "phone": "+420123",
            "first_name": first, "last_name": "Novak", "birth_date": "2016-03-01",
            "course_id": s.courses["violin"], "minutes": 45, "privacy": True})
    def mails(): return [m.split("\n")[:2] for m in w.mail()]
    print("1. POST /public/apply without sign-in, first_name 'Ann\\nX':", apply("Ann\nX", "evil@example.test")); w.flush()
    print("   outbox mails:", mails())
    [a] = [x for x in s.office.get("/applications") if "Ann" in x["student"]]
    s.office.post(f"/applications/{a['id']}/offer", {"student_id": a["student_id"], "start_date": "2026-09-01", "slot": s.slot()})
    print("2. office offers this child a place (200)"); w.flush(8)
    before = len(mails())
    print("3. another parent applies (should get a sign-in link):", apply("Eva", "other@example.test"))
    for wait in (15, 30):
        time.sleep(wait)
        print(f"   after {wait} s more: new mails: {len(mails()) - before}; messages consumer:", w.consumer("messages"))
    print("mails in outbox:", mails())
    print("failed deliveries:", len(FAILED)); print(*FAILED[:3], "...", FAILED[-2:], sep="\n")

globals()[sys.argv[1]]()
