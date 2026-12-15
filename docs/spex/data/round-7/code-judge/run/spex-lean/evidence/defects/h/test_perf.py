import time
from datetime import date
import pytest
from billing.models import Family, Invoice, Instrument, Rental, Term
from common import clock

HEADER = "date;amount;currency;variable_symbol;account_name;message\n"

def seed(world, n, with_rentals=False):
    world.at("2026-09-10T09:00")
    with world.apps["billing"].state.sessions.begin() as s:
        s.add(Term(id="t1", year_id="y", year_name="2026/27", number=1,
                   start=date(2026, 9, 1), end=date(2026, 12, 20)))
        for i in range(n):
            s.add(Family(id=f"f{i}", name=f"F{i}", language="cs", parents=[],
                         students=[{"id": f"s{i}", "name": f"S{i}"}]))
        s.flush()
        for i in range(n):
            if with_rentals:
                s.add(Instrument(id=f"i{i}", number=f"N{i}", kind="violin"))
                s.add(Rental(instrument_id=f"i{i}", student_id=f"s{i}", family_id=f"f{i}",
                             term_id="t1", start_date=date(2026, 9, 1)))
            else:
                s.add(Invoice(family_id=f"f{i}", term_id="t1", kind="term", status="issued",
                              number=f"2026-{i+1:04d}", issued_on=date(2026, 9, 1),
                              due_on=date(2026, 9, 15), total=100, customer={"name": f"F{i}"}))

@pytest.mark.parametrize("n", [20, 200, 2000])
def test_bank(world, n):
    seed(world, n)
    money = world.client("billing", "office")
    rows = "\n".join(f"2026-09-10;100.00;CZK;2026{i+1:04d};x;y" for i in range(n))
    t = time.time()
    r = money.post("/bank/import", {"content": HEADER + rows})
    print(f"\nBANK n_rows=n_families={n} result={r} seconds={time.time()-t:.2f}")

@pytest.mark.parametrize("n", [20, 200, 2000])
def test_rentals(world, n):
    seed(world, n, with_rentals=True)
    money = world.client("billing", "office")
    t = time.time()
    r = money.get("/rentals")
    print(f"\nRENTALS n_rentals=n_families={n} returned={len(r)} seconds={time.time()-t:.2f}")
