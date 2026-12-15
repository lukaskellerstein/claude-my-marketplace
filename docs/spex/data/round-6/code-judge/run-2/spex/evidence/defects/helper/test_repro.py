from test_005_messages import emails
from test_010_invoices import PRICE_45, Billing
from test_011_payments import row, load, to_sort, two_invoices, states, tell
import pytest

@pytest.fixture
def billing(world, monkeypatch):
    return Billing(world, monkeypatch)

def test_s1_2(billing):
    mine, theirs = two_invoices(billing)
    total, symbol = mine["total"], mine["variable_symbol"]
    extra = 2000
    load(billing, row(f"{total + extra}.00", symbol))
    [p] = to_sort(billing)
    print("PAYMENT on to-sort list:", p)
    r = billing.office.post(f"/api/billing/payments/{p['id']}/assign", json={"invoice_ids": [mine["id"]]})
    print("assign status", r.status_code, "invoice total", total, "payment", total + extra)
    print("invoice states", states(billing))
    print("to-sort list after:", to_sort(billing))
    for inv in billing.invoices(billing.anna):
        print("anna invoice:", {k: inv[k] for k in ("number","state","owed","total")})
    from sqlalchemy import text
    with billing.world.db("billing") as db:
        for t in ("payment", "payments", "allocation", "allocations", "payment_allocations"):
            try:
                print(t, [tuple(x) for x in db.execute(text(f"select * from {t}"))])
            except Exception: pass
    print("OBSERVE: payment of %d, invoice asked %d, %d is on no list, not credited" % (total+extra, total, extra))

def test_s1_1(world):
    world.parent("rodic@example.com")
    c = world.client()
    codes = {c.post("/api/identity/parent-link", json={"email": "rodic@example.com", "language": "en"}).status_code for _ in range(200)}
    print("status codes for 200 unauthenticated requests:", codes)
    pend = world.deliver("messages", source="identity")
    print("message requests published:", len(pend))
