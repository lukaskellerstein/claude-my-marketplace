import time
from datetime import date, datetime
import jwt, os
from sqlalchemy import event, select
from school import DIRECTOR, MON, OFFICE, School
from st_common import db, auth

HEADER = "date;amount;currency;variable_symbol;account_name;message\n"

def test_s11():
    from billing_app import bank
    msg = "x" * 700
    rows = bank.parse((HEADER + f"2026-08-20;100.00;CZK;123;Bob;{msg}\n").encode())
    print("key length", len(rows[0].key), "column is String(700)")
    from billing_app.models import Payment
    print("column:", [(c.name, c.type) for c in Payment.__table__.c if getattr(c.type, "length", None) == 700])
    assert len(rows[0].key) > 700

def test_s12(tmp_path, monkeypatch):
    s = School(tmp_path, monkeypatch); w = s.w
    w.at(date(2026, 10, 1))
    a = w.call(OFFICE, "POST", "billing", "/office/pay/2026-05/close")
    b = w.call(OFFICE, "POST", "billing", "/office/pay/2026-5/close")
    print("closed 2026-05 ->", a, "; closed 2026-5 ->", b)
    w.use("billing")
    with db.session() as se:
        from billing_app.models import MonthClose
        print("MonthClose rows:", [m.month for m in se.scalars(select(MonthClose))])
    print("closed list:", w.call(OFFICE, "GET", "billing", "/office/pay/months-closed") if False else "")
    print("view 2026-05 closed:", w.call(OFFICE, "GET", "billing", "/office/pay/2026-05")["closed"],
          "| view 2026-5 closed:", w.call(OFFICE, "GET", "billing", "/office/pay/2026-5")["closed"])

def count(w, name):
    n = [0]
    eng = w.factories[name][0].kw["bind"]
    event.listen(eng, "before_cursor_execute", lambda *a: n.__setitem__(0, n[0] + 1))
    return n

def make(tmp_path, monkeypatch, k):
    s = School(tmp_path, monkeypatch); w = s.w
    for i in range(k):
        s.enrol(MON if i % 2 == 0 else 1, "14:00" if i < 2 else "15:00", email=f"f{i}@example.com", first=f"C{i}") if i < 2 else None
    return s

def test_s13_s15(tmp_path, monkeypatch):
    import random
    s = School(tmp_path, monkeypatch); w = s.w
    # direct DB population of many families + issued invoices (billing db)
    from billing_app.models import Invoice, Family
    import billing_app.models as bm
    s.enrol(MON, "14:00"); s.issue()
    w.use("billing")
    with db.session() as se:
        tmpl = se.scalars(select(Invoice)).first()
        cols = {c.name: getattr(tmpl, c.name) for c in Invoice.__table__.c}
        fam = se.scalars(select(Family)).first()
        fcols = {c.name: getattr(fam, c.name) for c in Family.__table__.c}
    parent = s.parent("novak@example.com")
    results = {}
    for size in (10, 1000):
        w.use("billing")
        with db.session() as se:
            have = se.scalar(select(__import__("sqlalchemy").func.count()).select_from(Invoice))
            for i in range(have, size):
                f = dict(fcols); f["id"] = f"fam{size}-{i}"; f["email"] = f"e{size}{i}@x.cz"
                se.add(Family(**f))
                c = dict(cols); c["id"] = f"inv{size}-{i}"; c["number"] = f"9{size}-{i}"; c["family_id"] = f["id"]; c["seq"] = 1000 * (size // 10) + i + 5
                se.add(Invoice(**c))
            se.commit()
        n = count(w, "billing")
        t = time.time()
        r = w.call(OFFICE, "GET", "billing", "/office/invoices?status=issued") if False else None
        # find the unpaid list route
        for path in ("/office/unpaid",):
            t = time.time(); n[0] = 0
            res = w.call(OFFICE, "GET", "billing", path)
            results[size] = (len(res) if isinstance(res, list) else res, n[0], round(time.time() - t, 3))
            print(f"S1-3 size={size}: {path}: items/queries/seconds", results[size][1:], "items", len(res) if hasattr(res,'__len__') else '')
        from billing_app import invoicing
        w.use("billing"); n[0] = 0; t = time.time()
        with db.session() as se:
            invoicing.daily(se, date(2026, 12, 1)); se.commit()
        print(f"S1-5 size={size}: daily() queries/seconds", n[0], round(time.time() - t, 3))

def test_s14(tmp_path, monkeypatch):
    s = School(tmp_path, monkeypatch); w = s.w
    s.enrol(MON, "14:00")
    fam = next(f for f in w.call(OFFICE, "GET", "school", "/office/families") if f["email"] == "novak@example.com")
    w.use("identity")
    from identity_app.models import Account
    with db.session() as se:
        acc = se.scalar(select(Account).where(Account.family_id == fam["id"]))
        acct_id, name = acc.id, acc.name
    token = jwt.encode({"sub": acct_id, "role": "parent", "name": name, "family_id": fam["id"], "exp": 4_000_000_000},
                       os.environ["AUTH_SECRET"], algorithm="HS256")
    def me():
        c = w.clients["identity"]; c.cookies.clear(); c.cookies.set(auth.COOKIE, token)
        return c.get("/me")
    r = me(); print("before delete: /me", r.status_code, r.text)
    w.use("school")
    from school_app import families
    from school_app.models import Family
    with db.session() as se:
        families.delete_family(se, se.get(Family, fam["id"])); se.commit()
    w.pump()
    w.use("identity")
    with db.session() as se:
        print("accounts left for family:", se.scalar(select(Account).where(Account.family_id == fam["id"])))
        print("revoked rows:", se.execute(select(db.table("revoked_accounts"))).all())
    r = me(); print("after delete: /me", r.status_code, r.text)
    w.use("billing"); c = w.clients["billing"]; c.cookies.clear(); c.cookies.set(auth.COOKIE, token)
    r = c.get("/family/invoices"); print("after delete: billing /family/invoices", r.status_code, r.text[:100])
