from repro import *
s = school(); s.place("Anna"); s.drafts(); s.send()
i = s.invoices("Anna")[0]
s.money.post("/bank/import", {"content": "date;amount;currency;variable_symbol;account_name;message\n"
             f"2026-08-20;5000.00;CZK;{i['variable_symbol']};Anna;x"})
row = s.money.get("/bank/open")[0]
print("bank row:", row["amount"], row["reason"])
print("assign settle:", {k: v for k, v in s.money.post(f"/bank/{row['id']}/assign",
      {"invoice_id": i["id"], "settle": True}).items() if k in ("invoice_status", "received")})
print("cancel:", s.money.post(f"/invoices/{i['id']}/cancel")["status"])
for b in s.money.get("/pay-backs"): print("to pay back:", b["amount"], "|", b["reason"])
