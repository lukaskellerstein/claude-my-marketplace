import os, jwt
from school import OFFICE
import world
from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import sessionmaker
from st_common import auth

HEADER = "date;amount;currency;variable_symbol;account_name;message\n"
URI = open("/tmp/s1h-uri").read().replace("postgresql://", "postgresql+psycopg://")

def test_pg(tmp_path, monkeypatch):
    orig = world.create_engine
    def fake(url, *a, **k):
        if "billing.db" in str(url):
            e = orig(URI)
            with e.begin() as c:
                c.execute(text("drop schema public cascade; create schema public"))
            return e
        return orig(url, *a, **k)
    monkeypatch.setattr(world, "create_engine", fake)
    from school import School
    s = School(tmp_path, monkeypatch); w = s.w
    c = w.clients["billing"]
    c.cookies.set(auth.COOKIE, jwt.encode({"sub": OFFICE.id, "role": "office", "name": "Olga", "family_id": None, "exp": 4_000_000_000}, os.environ["AUTH_SECRET"], algorithm="HS256"))
    def up(body):
        w.use("billing").close()
        try:
            r = c.post("/office/bank-statement", files={"file": ("s.csv", (HEADER + body).encode())})
            return f"HTTP {r.status_code} {r.text[:150]}"
        except Exception as e:
            return f"server raised {type(e).__name__}: {str(e).splitlines()[0][:200]}"
    def count():
        with w.use("billing") as db:
            return db.execute(text("select count(*) from payments")).scalar()
    good = "2026-08-20;100.00;CZK;;Ok;fine\n"
    print("payments before:", count())
    print("1) good file only:", up(good), "-> payments:", count())
    print("2) good row + one row with 700-char message:", up("2026-08-21;200.00;CZK;;Ok2;fine2\n2026-08-20;5.00;CZK;;Bob;" + "x"*700 + "\n"), "-> payments:", count())
    print("3) good row + one row with amount 10000000000:", up("2026-08-22;300.00;CZK;;Ok3;fine3\n2026-08-20;10000000000.00;CZK;;Bob;big\n"), "-> payments:", count())
