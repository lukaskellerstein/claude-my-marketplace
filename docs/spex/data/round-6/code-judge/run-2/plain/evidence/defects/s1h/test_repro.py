from datetime import date
import pytest
from school import DIRECTOR, FRI, MON, OFFICE, School
from st_common import auth
from sqlalchemy import select

HEADER = "date;amount;currency;variable_symbol;account_name;message\n"

def test_s1_1(tmp_path, monkeypatch):
    s = School(tmp_path, monkeypatch); w = s.w
    parent, _ = s.enrol(MON, "14:00")
    with w.use("identity") as db:
        from identity_app.models import Account
        acc = db.scalar(select(Account).where(Account.family_id == parent.family_id))
        real = auth.User(acc.id, "parent", acc.name, acc.family_id)
        print("identity account id (token sub):", acc.id)
    parent = real
    print("before delete GET /me:", w.call(parent, "GET", "identity", "/me"))
    w.call(OFFICE, "POST", "school", f"/office/families/{parent.family_id}/leave")
    w.at(date(2028, 1, 5))
    from school_app.main import daily
    with w.use("school") as db:
        daily(db, w.now.date()); db.commit()
    w.pump()
    with w.use("identity") as db:
        from identity_app.models import Account
        print("account row still exists:", db.get(Account, parent.id) is not None)
        rev = auth.table("revoked_accounts")
        print("revoked_accounts rows:", db.execute(select(rev)).all())
    r = w.call(parent, "GET", "identity", "/me")
    print("after delete GET /me ->", r)
    r2 = w.call(parent, "GET", "billing", "/family/invoices")
    print("after delete GET /family/invoices ->", str(r2)[:200])

def test_s1_2(tmp_path, monkeypatch):
    s = School(tmp_path, monkeypatch); w = s.w
    parent, anna = s.enrol(MON, "14:00", duration=45)
    w.at(date(2026, 10, 1))
    s.mark_all(date(2026, 9, 30))
    w.call(OFFICE, "POST", "billing", "/office/pay/2026-09/close")
    print("closed 2026-09 pay:", w.call(OFFICE, "GET", "billing", "/office/pay/2026-09")["rows"][0]["pay"])
    lesson = s.lesson_of(anna, "2026-09-14")
    # edit a lesson of September: restore the cancelled? use rate change instead (rates feed pay)
    w.call(DIRECTOR, "PUT", "billing", f"/director/rates/{s.eva.id}", json={"individual": 999, "group": 999})
    print("2026-09 after rate change:", w.call(OFFICE, "GET", "billing", "/office/pay/2026-09")["rows"][0]["pay"])
    alt = w.call(OFFICE, "GET", "billing", "/office/pay/2026-9")
    print("GET /office/pay/2026-9 closed?", alt["closed"], "pay:", alt["rows"][0]["pay"])
    w.call(OFFICE, "POST", "billing", "/office/pay/2026-9/close")
    print("second close with '2026-9' accepted (HTTP 200)")
    print("closed months list:", w.call(OFFICE, "GET", "billing", "/office/months"))

def test_s1_3(tmp_path, monkeypatch):
    s = School(tmp_path, monkeypatch); w = s.w
    good = "2026-08-20;100.00;CZK;;Ok;fine\n"
    f = lambda body: {"file": ("s.csv", (HEADER + body).encode())}
    for label, body in [("long message 700 chars", good + "2026-08-20;5.00;CZK;;Bob;" + "x"*700 + "\n"),
                        ("amount 10000000000", good + "2026-08-20;10000000000.00;CZK;;Bob;big\n")]:
        print("---", label)
        try:
            r = w.clients["billing"]
            w.use("billing").close()
            import jwt, os
            from st_common import auth as a
            tok = jwt.encode({"sub": OFFICE.id, "role": "office", "name": OFFICE.name, "family_id": None, "exp": 4_000_000_000}, os.environ["AUTH_SECRET"], algorithm="HS256")
            r.cookies.set(a.COOKIE, tok)
            resp = r.post("/office/bank-statement", files=f(body))
            print("HTTP", resp.status_code, resp.text[:200])
        except Exception as e:
            print("EXC", type(e).__name__, str(e)[:300])
        print("payments imported:", len(w.call(OFFICE, "GET", "billing", "/office/payments?status=unmatched")))
