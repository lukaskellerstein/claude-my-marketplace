import tempfile
from common_setup import *
from app.events import billing
out = tempfile.mkdtemp()
F = family(["jan_novak@example.test", "jan-novak@example.test"])
issued, _ = billing.handlers("http://x")
testing.deliver(db, shared, issued, "invoice_issued", {"family_id": F, "number": "2027001", "total": "100",
    "due_on": "2027-01-10", "variable_symbol": "1"})
print("deliver_pending returned", deliver(out))
for r in sorted(rows(), key=lambda r: r[1]): print("row  : to=%s state=%s key=%s" % (r[1], r[2], r[3]))
print("files:", files(out))
for p in (Path(out) / "email").glob("*"):
    print([l for l in p.read_text().splitlines() if l.startswith("To:")])
