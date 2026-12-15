from billed import Billed
HEADER = "date;amount;currency;variable_symbol;account_name;message\n"

def test_s16(world):
    world.at("2026-08-18T09:00")
    school = Billed(world).build()
    school.place("Anna"); school.drafts(); school.send()
    inv = school.invoices("Anna")[0]
    print("invoice total:", inv["total"], inv["status"])
    school.money.post("/bank/import", {"content": HEADER + "2026-09-03;1000.00;CZK;20260001;x;y"})
    world.flush()
    row = school.money.get("/bank/open")[0]
    print("bank row amount:", row["amount"], row["reason"])
    r = school.money.post(f"/bank/{row['id']}/assign", {"invoice_id": inv["id"], "settle": True})
    print("assign:", r["invoice_status"], "received", r["received"])
    school.money.post(f"/invoices/{inv['id']}/cancel")
    print("pay_backs:", [(p["amount"], p["reason"]) for p in school.money.get("/pay-backs")])
