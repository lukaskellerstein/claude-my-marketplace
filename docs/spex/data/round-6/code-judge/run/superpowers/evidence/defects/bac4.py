import datetime as dt, time
from bac_common import *
from sqlalchemy import event
from st_billing import main, models as m


def run(n):
    d = db("billing", m)
    with d.session() as s:
        for i in range(n):
            f = f"f{i:06d}"
            s.add(m.Family(id=f, name=f, email=f + "@example.com", language="cs", blocked=True))
            for k in (0, 1):  # two overdue invoices per family; the file pays the first
                seq = i * 2 + k + 1
                s.add(m.Invoice(number=f"2026-{seq:04d}", year=2026, seq=seq, family_id=f, family_name=f, family_email="x@example.com",
                                language="cs", term_id="t", term_label="t", issued=dt.date(2026, 8, 15), due=dt.date(2026, 8, 29), total=1000))
    body = "date;amount;currency;variable_symbol;account_name;message\n" + "".join(
        f"2026-12-01;1000;CZK;2026{i * 2 + 1:04d};n;m\n" for i in range(n))
    c = TestClient(main.create(d), headers={"x-user-id": "o", "x-role": "office"})
    t = time.perf_counter()
    r = c.post("/api/billing/bank-import", json={"content": body})
    sec = time.perf_counter() - t
    print(f"families={n} overdue invoices={2 * n} rows={n}: {r.status_code} {r.json()}  {sec:.3f} s", flush=True)
    return sec


run(5)  # warm-up, not counted
a = min(run(20) for _ in range(3))
b = run(2000)
print(f"data x100: time x{b / a:.0f}  ({a:.3f} s -> {b:.1f} s)")
