import sys
from harness import *

def school_at(when="2026-08-18T09:00"):
    w = new_world(); w.at(when)
    return Billed(w).build()

def short(invs):
    return [(i["number"], i["kind"], i["status"], i["total"], [(l["kind"], l["amount"]) for l in i["lines"]]) for i in invs]

def roo2():
    s = school_at()
    p = s.place("Anna"); print("place Anna 45 min from 2026-09-01:", p["status"])
    print("drafts:", s.drafts()); print(" ", short(s.invoices("Anna")))
    ended = s.office.post(f"/places/{p['id']}/end", {"end_date": "2026-09-01"}); s.world.flush()
    print("end place, end_date 2026-09-01 (term start):", ended["status"], "| lessons left on place:", len(s.lessons(p)))
    print("draft after the end:", short(s.invoices("Anna")))
    print("send all drafts:", s.send())
    print(" ", short(s.invoices("Anna")))
    for m in s.world.mail("anna@example.test") + s.world.mail("Anna@example.test"):
        print("--- mail ---"); print(m[:500])

def roo3():
    s = school_at("2026-03-01T09:00")
    fam = s.families["Anna"]
    print("mark left 2026-03-01:", s.office.post(f"/families/{fam}/left", {"date": "2026-03-01"})["left_on"])
    s.world.at("2026-08-18T09:00")
    s.world.client("school", None).post("/public/apply", {"parent_name": "P Anna", "email": "anna@example.test",
        "phone": "+420123", "first_name": "Anna", "last_name": "X", "birth_date": "2016-03-01",
        "course_id": s.courses["violin"], "minutes": 45, "privacy": True})
    print("2026-08-18: same parent applies again (201)")
    a = s.place("Anna", term=1); b = s.place("Anna", term=2, start_date="2027-02-01", start="16:00")
    s.world.flush()
    f = s.office.get(f"/families/{fam}")
    print("office places Anna in both terms:", a["status"], b["status"], "| family left_on is still:", f["left_on"])
    s.world.at("2027-02-28T06:00"); s.world.jobs()
    print("2027-02-28 after daily jobs, families:", [x["name"] for x in s.office.get("/families")])
    print("  term 2 lessons of Anna:", len(s.lessons(b)))
    s.world.at("2027-03-02T06:00"); s.world.jobs()
    print("2027-03-02 after daily jobs, families:", [x["name"] for x in s.office.get("/families")])
    print("  GET family Anna:", s.office.get(f"/families/{fam}", expect=404))
    print("  GET lessons of the term 2 place:", s.office.get(f"/places/{b['id']}/lessons"))

def roo5():
    s = school_at()
    s.place("Anna"); s.drafts(); s.send()
    [inv] = s.invoices("Anna"); print("invoice", inv["number"], inv["total"], inv["status"])
    csv = "date;amount;currency;variable_symbol;account_name;message\n2026-08-20;7000;CZK;%s;Anna;x" % inv["variable_symbol"]
    print("bank import 7000 CZK:", s.money.post("/bank/import", {"content": csv}))
    [r] = s.money.get("/bank/open"); print("open row:", r["amount"], r["reason"])
    out = s.money.post(f"/bank/{r['id']}/assign", {"invoice_id": inv["id"], "settle": True})
    print("assign settle=true:", out["invoice_status"], "received", out["received"])
    print("cancel:", s.money.post(f"/invoices/{inv['id']}/cancel")["status"])
    print("to-pay-back list:", [(p["amount"], p["reason"]) for p in s.money.get("/pay-backs")])

def roo6():
    s = school_at(); s.siblings()
    s.place("Ema", minutes=30); s.drafts(); s.send()
    print("first invoice:", short(s.invoices("Trio")))
    s.place("Filip", minutes=60, start="15:00"); s.world.flush()
    inv = s.invoices("Trio"); print("after Filip (60 min, from 2026-09-01):", short(inv))
    print("total billed:", sum(i["total"] for i in inv), "| discount lines:",
          [l["amount"] for i in inv for l in i["lines"] if l["kind"] == "discount"],
          "| expected 10200 + 5400 - 540 =", 10200 + 5400 - 540)

globals()[sys.argv[1]]()
