"""POST /statements timed with N stored invoices and N new rows, N and 100 N."""
import time, uuid, sys
from datetime import date
from h import *
from app.db.models import Invoice

for n in (200, 20000):
    client, db, shop = start()
    with db.transaction() as session:
        session.add_all(Invoice(number=f"2020-{i:06d}", family_id=uuid.uuid4(), term_id=uuid.uuid4(),
            issued_on=date(2020,1,1), due_on=date(2020,1,15), total=100, state="paid",
            snapshot={"lines": []}) for i in range(n))
    content = "date;amount;currency;variable_symbol;account_name;message\n" + "".join(
        f"{clock.today()};100;CZK;9{i:09d};A;m{i}\n" for i in range(n))
    t = time.perf_counter()
    a = client.post("/statements", files={"file": ("v.csv", content.encode(), "text/csv")}, headers=OFFICE)
    print(f"N={n}: invoices={n} rows={n} bytes={len(content)} -> {a.status_code} {a.text} time={time.perf_counter()-t:.2f}s", flush=True)
    client.__exit__(None, None, None); db.engine.dispose()
