import time
import uuid
from datetime import timedelta

from app.db.models import Invoice
from common import clock, testing


def seed(db, count):
    today = clock.today()
    with db.transaction() as session:
        session.add_all(
            Invoice(number=f"2026-{n:05d}", family_id=uuid.uuid4(), term_id=uuid.uuid4(),
                    issued_on=today, due_on=today + timedelta(days=14), total=7800,
                    snapshot={"lines": [], "family": ["x"], "language": "cs"}, state="issued")
            for n in range(1, count + 1))


def load(client, rows):
    content = "date;amount;currency;variable_symbol;account_name;message\n" + "".join(
        f"{clock.today()};7800;CZK;2026{n:05d};A;m{n}\n" for n in range(1, rows + 1))
    start = time.perf_counter()
    a = client.post("/statements", files={"file": ("v.csv", content.encode(), "text/csv")},
                    headers=testing.headers("office"))
    took = time.perf_counter() - start
    assert a.status_code == 201, a.text
    return took, a.json()


def test_roo7(client, db):
    from app.db.models import Base
    results = []
    for invoices, rows in ((100, 10), (100, 10), (10000, 1000)):
        testing.reset(db, Base.metadata)
        seed(db, invoices)
        took, counts = load(client, rows)
        results.append(took)
        print(f"\n{invoices} invoices, {rows} rows: {took:.3f} s {counts}")
    print(f"100x the data costs {results[2] / results[1]:.0f}x the time (first small run is warm-up)")
