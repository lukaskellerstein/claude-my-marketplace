import sys, time, tempfile, datetime
sys.path.insert(0, "/Users/lukaskellerstein/.cache/spex-bench/round-6/judge-2/spex-lean/clean/backend")
from pathlib import Path
from fastapi.testclient import TestClient
from common.migrate import migrate
from common.settings import Settings
from common.auth import make_token, Principal
from billing.app import create_app
from billing.models import Family, Instrument, Rental
S = "test-secret-test-secret-test-secret-1234"
def run(n):
    d = Path(tempfile.mkdtemp()); url = f"sqlite:///{d}/billing.db"; migrate("billing", url)
    app = create_app(Settings(service="billing", database_url=url, internal_secret=S))
    with app.state.sessions.begin() as s:
        for i in range(n):
            s.add(Family(id=f"f{i}", name=f"F{i}", language="cs", parents=[], students=[{"id": f"s{i}", "name": f"Kid {i}"}]))
            s.add(Instrument(id=f"i{i}", number=f"N{i}", kind="violin"))
            s.add(Rental(id=f"r{i}", instrument_id=f"i{i}", student_id=f"s{i}", family_id=f"f{i}", term_id="t", start_date=datetime.date(2026,9,1)))
    c = TestClient(app); h = {"X-Auth-Token": make_token(Principal("u","office","o@x.t"), S, 3600)}
    out = {}
    for p in ("/rentals", "/instruments"):
        t = time.time(); r = c.get(p, headers=h); out[p] = (r.status_code, len(r.json()), round(time.time()-t, 2))
    return out
for n in map(int, sys.argv[1:]): print("families=rentals=instruments", n, run(n), flush=True)
