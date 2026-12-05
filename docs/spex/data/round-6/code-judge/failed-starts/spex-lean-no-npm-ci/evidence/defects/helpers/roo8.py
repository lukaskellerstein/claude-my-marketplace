"""Time POST /bank/import: N families, N issued invoices, N matching rows."""
import sys, time
from datetime import date
from repro import *
from sqlalchemy import event
from billing import models as m

N = int(sys.argv[1])
s = school("2026-08-18T09:00")
app = s.world.apps["billing"]
with app.state.sessions.begin() as db:
    for i in range(N):
        fid = f"fam-{i}"
        parents = [{"id": f"p{i}", "name": "p", "email": f"p{i}@example.test", "phone": "+420"}]
        db.add(m.Family(id=fid, name=f"F{i}", language="cs", parents=parents, students=[]))
        db.add(m.Invoice(family_id=fid, term_id=s.term(1)["id"], kind="term", status="issued",
                         number=f"2026-{i+1:04d}", total=7800, issued_on=date(2026, 8, 18),
                         due_on=date(2026, 9, 1), customer={"name": f"F{i}", "language": "cs", "parents": []}))
body = "date;amount;currency;variable_symbol;account_name;message\n" + "\n".join(
    f"2026-08-18;7800.00;CZK;2026{i+1:04d};n;x" for i in range(N))
queries = [0]
event.listen(app.state.sessions.kw["bind"], "before_cursor_execute",
             lambda *a: queries.__setitem__(0, queries[0] + 1))
t = time.perf_counter()
result = s.money.post("/bank/import", {"content": body})
print(f"families=invoices=rows={N}: {time.perf_counter() - t:.3f} s, {queries[0]} queries, {result}")
