import sys, time, statistics
from datetime import date
from harness import *
from billing import models as bm

def families(db, n):
    for i in range(n):
        db.add(bm.Family(id=f"f{i:05}", name=f"F{i:05}", language="cs",
            parents=[{"id": f"p{i}", "name": "P", "email": f"p{i}@example.test", "phone": ""}],
            students=[{"id": f"s{i:05}", "name": f"S {i}"}]))

def setup(n):
    w = new_world(); w.at("2026-10-01T09:00")
    money = w.client("billing", "office")
    return w, money, w.apps["billing"].state.sessions

def roo7(n):
    """n families, n instruments, n open rentals."""
    w, money, sessions = setup(n)
    with sessions.begin() as db:
        families(db, n)
        db.add(bm.Term(id="t1", year_id="y", year_name="2026/27", number=1, start=date(2026, 9, 1), end=date(2027, 1, 31)))
        for i in range(n):
            db.add(bm.Instrument(id=f"i{i:05}", number=f"V{i}", kind="violin"))
            db.add(bm.Rental(id=f"r{i:05}", instrument_id=f"i{i:05}", student_id=f"s{i:05}",
                             family_id=f"f{i:05}", term_id="t1", start_date=date(2026, 9, 1)))
    out = {}
    for path in ("/rentals", "/instruments"):
        times = []
        for _ in range(3 if n < 500 else 1):
            t = time.perf_counter(); got = money.get(path); times.append(time.perf_counter() - t)
        assert len(got) == n
        out[path] = statistics.median(times)
    return out

def roo8(n):
    """n families, each with one issued invoice, one bank statement paying all of them."""
    w, money, sessions = setup(n)
    with sessions.begin() as db:
        families(db, n)
        for i in range(n):
            db.add(bm.Invoice(family_id=f"f{i:05}", term_id="t1", kind="term", status="issued",
                number=f"2026-{i+1:04}", issued_on=date(2026, 9, 1), due_on=date(2026, 9, 15), total=7800,
                customer={"name": f"F{i}", "language": "cs", "parents": []}))
    csv = "date;amount;currency;variable_symbol;account_name;message\n" + "".join(
        f"2026-09-10;7800;CZK;2026{i+1:04};a;m\n" for i in range(n))
    t = time.perf_counter(); got = money.post("/bank/import", {"content": csv}); took = time.perf_counter() - t
    assert got["paid"] == n, got
    return {"/bank/import": took}

fn = globals()[sys.argv[1]]
fn(5)  # warm up imports and caches
cache = {}
for small, big in ((5, 500), (10, 1000), (20, 2000)):
    a, b = fn(small), fn(big)
    for k in a:
        print(f"{k}: n={small}: {a[k]*1000:.1f} ms | n={big}: {b[k]*1000:.1f} ms | 100x data -> {b[k]/a[k]:.0f}x time", flush=True)
