"""Part A: real concurrent HTTP-level requests. Part B: forced interleaving (invoice txn held open)."""
import threading
from h import *
from app.domain import invoicing, corrections
from app.db.models import TermCopy

def setup():
    client, db, shop = start()
    family, (child,) = shop.family()
    enr = shop.enrol(family, child, shop.piano)
    shop.run()
    inv = shop.invoices(family)[0]
    shop.statement(f"7800;CZK;{inv['variable_symbol']};A;x")
    a = client.post(f"/invoices/{inv['id']}/credit-notes", json={"amount": 1000, "reason": "r"}, headers=OFFICE)
    assert a.status_code == 201, a.text
    shop.enrol(family, child, shop.violin)
    return client, db, shop, family

print("--- A: POST /invoice-runs and POST /families/{id}/repayments started together ---")
hits, TRIES = 0, 10
for n in range(TRIES):
    client, db, shop, family = setup()
    gate = threading.Barrier(2)
    out = {}
    def go(name, url, body):
        gate.wait()
        a = client.post(url, json=body, headers=OFFICE)
        out[name] = (a.status_code, a.text)
    t = [threading.Thread(target=go, args=("run", "/invoice-runs", {"term_id": shop.term})),
         threading.Thread(target=go, args=("repay", f"/families/{family}/repayments", {"amount": 1000, "note": "cash"}))]
    [x.start() for x in t]; [x.join() for x in t]
    bal = client.get(f"/families/{family}/credit", headers=OFFICE).json()["balance"]
    print(f"try {n}: run={out['run'][0]} repay={out['repay'][0]} final balance={bal} second invoice total={shop.invoices(family)[1]['total']}")
    hits += bal < 0
    client.__exit__(None, None, None); db.engine.dispose()
print(f"negative balance in {hits} of {TRIES}")

print("--- B: invoice transaction (invoicing.issue, what the run does) held open before commit ---")
client, db, shop, family = setup()
print("before:"); credit(client, family)
with db.transaction() as session:
    made = invoicing.issue(session, session.get(TermCopy, uuid.UUID(shop.term)), uuid.UUID(family), "office")
    print("invoice issued, not yet committed; total =", made.total)
    post(client, f"/families/{family}/repayments", {"amount": 1000, "note": "cash"})
print("after commit:"); invoices(shop, family); credit(client, family)
