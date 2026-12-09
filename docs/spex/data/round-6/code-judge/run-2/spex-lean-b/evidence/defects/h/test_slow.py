import time, uuid, pytest
from billed import Billed
from billing.models import Family, Invoice, Rental, Instrument
HEADER = "date;amount;currency;variable_symbol;account_name;message\n"

@pytest.fixture
def school(world):
    world.at("2026-08-18T09:00")
    s = Billed(world).build(); s.place("Anna"); s.drafts(); s.send(); return s

def fams(session, n):
    for i in range(n):
        session.add(Family(id=str(uuid.uuid4()), name=f"F{i}", language="cs", parents=[], students=[{"id": str(uuid.uuid4()), "name": "x"}]))

@pytest.mark.parametrize("rows,families", [(10, 100), (100, 10000)])
def test_s12(school, rows, families):
    app = school.world.apps["billing"]
    with app.state.sessions.begin() as s:
        fams(s, families)
        for i in range(rows):
            s.add(Invoice(family_id="x", term_id="t", kind="term", status="issued", number=f"2026-{1000+i}",
                          issued_on=None, due_on=None, total=100, customer={"name": "c"}))
    content = HEADER + "\n".join(f"2026-09-03;100.00;CZK;2026{1000+i};N;m" for i in range(rows))
    t = time.perf_counter()
    r = school.money.post("/bank/import", {"content": content})
    print(f"\nS1-2 rows={rows} families={families} -> {r} in {time.perf_counter()-t:.3f}s")

@pytest.mark.parametrize("rentals,families", [(10, 100), (100, 10000)])
def test_s13(school, rentals, families):
    from datetime import date
    app = school.world.apps["billing"]
    with app.state.sessions.begin() as s:
        fams(s, families)
        s.flush()
        sid = s.query(Family).all()[-1].students[0]["id"]
        for i in range(rentals):
            ins = Instrument(number=f"I{i}", kind="violin")
            s.add(ins); s.flush()
            s.add(Rental(instrument_id=ins.id, student_id=sid, family_id="x", term_id="t", start_date=date(2026, 9, 1)))
    t = time.perf_counter()
    r = school.money.get("/rentals")
    print(f"\nS1-3 rentals={rentals} families={families} -> {len(r)} rows in {time.perf_counter()-t:.3f}s")
