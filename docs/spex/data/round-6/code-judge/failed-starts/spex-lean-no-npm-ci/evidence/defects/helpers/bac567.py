import sys
from common_repro import *

def show(s, label):
    print(label, [(i["number"], i["status"], i["kind"], i["total"], s.amounts(i)) for i in s.invoices()])

case = sys.argv[1]
w, s = setup()
if case == "5":
    a = s.place("Anna")
    s.drafts(); show(s, "drafts:")
    print("end place from term start:", s.office.post(f"/places/{a['id']}/end", {"end_date": "2026-09-01"}))
    w.flush()
    print("lessons of the place:", len(s.lessons(a)))
    print("billing got place.saved:", [(e["status"], e["lessons"]) for e in w.events("place.saved")])
    show(s, "draft after ending:")
    print("send:", s.send()); show(s, "sent:")
elif case == "6":
    s.siblings()
    s.place("Ema", minutes=30)
    s.drafts(); s.send(); show(s, "A (Ema, 30 min, 5400) invoiced:")
    s.place("Filip", minutes=60, weekday=1)
    w.flush(); show(s, "after B (Filip, 60 min, 10200) joins:")
    print("--- control: both places before the invoice ---")
    w, s = setup(); s.siblings()
    s.place("Ema", minutes=30); s.place("Filip", minutes=60, weekday=1)
    s.drafts(); s.send(); show(s, "both together:")
elif case == "7":
    s.place("Anna"); s.drafts(); s.send()
    inv = s.invoices()[0]
    short = inv["total"] - 800
    s.money.post("/bank/import", {"content": "date;amount;currency;variable_symbol;account_name;message\n"
        f"2026-08-21;{short};CZK;{inv['variable_symbol']};A;x"})
    row = s.money.get("/bank/open")[0]
    print("invoice total", inv["total"], "| bank row", row["amount"], row["reason"])
    print("assign settle=true:", s.money.post(f"/bank/{row['id']}/assign", {"invoice_id": inv["id"], "settle": True})["invoice_status"])
    s.money.post(f"/invoices/{inv['id']}/cancel")
    print("pay-backs:", [(p["amount"], p["reason"]) for p in s.money.get("/pay-backs")], "| received:", short)
