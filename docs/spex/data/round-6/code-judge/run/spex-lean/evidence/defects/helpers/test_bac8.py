import time
from datetime import date

import pytest

from billing.models import Family, Instrument, Rental, Term


@pytest.mark.parametrize("families,rented", [(40, 20), (4000, 2000)])
def test_bac8(world, families, rented):
    with world.apps["billing"].state.sessions.begin() as s:
        s.add(Term(id="t1", year_id="y", year_name="2026/27", number=1,
                   start=date(2026, 9, 1), end=date(2027, 1, 31)))
        for i in range(families):
            s.add(Family(id=f"f{i}", name=f"F{i}", language="cs", parents=[],
                         students=[{"id": f"s{i}", "name": f"S{i}"}]))
        for i in range(rented):
            s.add(Instrument(id=f"i{i}", number=f"V{i}", kind="violin"))
            s.add(Rental(id=f"r{i}", instrument_id=f"i{i}", student_id=f"s{i * 2}",
                         family_id=f"f{i * 2}", term_id="t1", start_date=date(2026, 9, 1)))
    office = world.client("billing", "office")
    office.get("/terms")  # warm up
    for path in ("/rentals", "/instruments"):
        start = time.perf_counter()
        n = len(office.get(path))
        print(f"\nfamilies={families} rentals={rented} GET {path}: {n} rows in "
              f"{time.perf_counter() - start:.3f} s")
