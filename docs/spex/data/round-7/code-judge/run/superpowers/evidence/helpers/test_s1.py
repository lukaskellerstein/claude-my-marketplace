import sys, time
sys.path.insert(0, "/Users/lukaskellerstein/.cache/spex-bench/round-7/judge/superpowers/clean/backend/tests")
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select, event
from test_billing import World, models, invoicing, payments, Database, clock, at, D

@pytest.fixture
def db(pg_url):
    yield Database.fresh(pg_url("cjs1"), models.Base)
    clock.freeze(None)

@pytest.fixture
def w(db):
    with db.session() as s:
        yield World(db, s)

def test_s1_1(w):
    w.enrol("e1"); invoicing.send(w.s, "t1")
    inv = w.invoices()[0]; w.s.commit()
    c = TestClient(w.app, headers={"x-user-id": "u", "x-role": "parent", "x-family-id": "f1"})
    print("paid_on before:", inv.paid_on, "outstanding:", invoicing.outstanding(w.s, inv))
    r = c.post(f"/api/billing/me/invoices/{inv.id}/card"); print("POST card", r.status_code, r.json())
    sid = r.json()["url"].rsplit("/", 1)[1]
    r = c.post(f"/api/billing/fake-card/{sid}", json={"outcome": "paid"}); print("POST fake-card paid", r.status_code, r.json())
    w.s.expire_all()
    inv = w.s.get(models.Invoice, inv.id)
    print("paid_on after:", inv.paid_on, "outstanding:", invoicing.outstanding(w.s, inv))
    for p in w.s.scalars(select(models.Payment)): print("Payment", p.source, p.amount, p.status, p.message)
    assert inv.paid_on

def test_s1_3(w):
    res = {}
    for n in (20, 200):
        w.s.query(models.Invoice).delete() if False else None
        for i in range(n):
            f = f"g{n}_{i}"; w.family(f); w.enrol(f"e{n}_{i}", family=f)
        invoicing.send(w.s, "t1"); w.s.flush(); w.s.commit()
        cnt = [0]
        def hook(*a, **k): cnt[0] += 1
        eng = w.s.get_bind()
        event.listen(eng, "before_cursor_execute", hook)
        c = TestClient(w.app, headers={"x-user-id": "u", "x-role": "office", "x-family-id": ""})
        t = time.time(); r = c.get("/api/billing/overview"); dt = time.time() - t
        event.remove(eng, "before_cursor_execute", hook)
        total = w.s.query(models.Invoice).count()
        print(f"overview status={r.status_code} invoices_total={total} seconds={dt:.3f} sql_statements={cnt[0]}")

from test_billing import BANK
@pytest.mark.parametrize("n", [20, 2000])
def test_s1_2(w, n):
    for i in range(n):
        f = f"h{i}"; w.family(f); w.enrol(f"e{i}", family=f)
    invoicing.send(w.s, "t1"); w.s.flush(); w.s.commit()
    invs = [i for i in w.s.scalars(select(models.Invoice))]
    text = BANK + "".join(f"2026-09-03;{i.total};CZK;{i.number.replace('-','')};X;pay\n" for i in invs)
    cnt = [0]
    def hook(*a, **k): cnt[0] += 1
    eng = w.s.get_bind(); event.listen(eng, "before_cursor_execute", hook)
    t = time.time(); r = payments.load(w.s, text); dt = time.time() - t
    print(f"bank import families={n} matched_rows={r['matched']} seconds={dt:.3f} sql_statements={cnt[0]}")
