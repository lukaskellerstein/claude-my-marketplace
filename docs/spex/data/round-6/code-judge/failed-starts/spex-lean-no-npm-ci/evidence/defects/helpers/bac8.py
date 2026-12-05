import sys, tempfile, time, random
from datetime import date
from pathlib import Path
from common_repro import World
from billing.models import Family, Instrument, Rental, Term

def run(n):
    w = World(Path(tempfile.mkdtemp(prefix="cj-repro-")))
    random.seed(1)
    with w.apps["billing"].state.sessions.begin() as db:
        db.add(Term(id="t", year_id="y", year_name="2026/27", number=1, start=date(2026,9,1), end=date(2027,1,31)))
        for i in range(n):
            db.add(Family(id=f"f{i}", name=f"F{i}", language="cs", parents=[], students=[{"id": f"s{i}", "name": f"S {i}"}]))
            db.add(Instrument(id=f"i{i}", number=f"N{i}", kind="violin", size="", condition="", in_repair=False))
        db.flush()
        for i in range(n):
            db.add(Rental(id=f"r{i}", instrument_id=f"i{i}", student_id=f"s{i}", family_id=f"f{i}", term_id="t", start_date=date(2026,9,1)))
    c = w.client("billing", "office")
    c.get("/terms")
    for path in sys.argv[1:]:
        best = None
        for _ in range(3 if n < 1000 else 1):
            t = time.perf_counter(); out = c.get(path); d = time.perf_counter() - t
            best = d if best is None else min(best, d)
        assert len(out) == n and (path != "/rentals" or all(x["student"] for x in out))
        print(f"families={n} rentals={n} GET {path}: {best:.3f} s", flush=True)

for n in (30, 3000):
    run(n)
