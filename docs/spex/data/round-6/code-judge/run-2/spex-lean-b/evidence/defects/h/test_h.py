import pytest
from billed import Billed
HEADER = "date;amount;currency;variable_symbol;account_name;message\n"

@pytest.fixture
def school(world):
    world.at("2026-08-18T09:00")
    s = Billed(world).build(); s.place("Anna"); s.drafts(); s.send(); return s

def test_s11(school):
    inv = school.invoices("Anna")[0]
    p = school.world.client("billing", "parent", school.parents["Anna"])
    print("before:", inv["status"], inv["total"])
    started = p.post(f"/my/invoices/{inv['id']}/card")
    print("start:", started)
    r = p.post(f"/my/card/{started['payment_id']}", {"answer": "success"})
    print("finish status:", r["status"])
    print("after:", school.invoices("Anna")[0]["status"])
    assert school.invoices("Anna")[0]["status"] == "paid"
