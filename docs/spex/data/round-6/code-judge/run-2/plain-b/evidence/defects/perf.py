import sys, time, uuid
from datetime import date, timedelta
from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import sessionmaker
from st_common import db as stdb
from billing_app.models import *
from billing_app import events as ev, routes, invoicing

url = sys.argv[1]; which = sys.argv[2]; n = int(sys.argv[3])
eng = create_engine(url)
Base.metadata.drop_all(eng); Base.metadata.create_all(eng)
stdb._factory = sessionmaker(eng, expire_on_commit=False); stdb._bases[0] = Base
cnt = [0]
event.listen(eng, "before_cursor_execute", lambda *a, **k: cnt.__setitem__(0, cnt[0] + 1))
s = stdb.session()
today = date(2026, 12, 6)
def fam(i): return Family(id=f"f{i}", name=f"F{i}", email="a@b", language="cs", address="x")
def inv(i, fid, st="issued", old=False):
    return Invoice(id=f"i{i}", number=f"2026-{i:04d}", year=2026, seq=i, family_id=fid, term_id="t", term_label="x",
        issued_on=today - timedelta(days=4000 if old else 60), due_on=today - timedelta(days=40), total=100, status=st,
        family_name="n", family_address="a", language="cs", issuer={"bank_account":"1","name":"s","address":"a","ico":"1"})
if which == "S1-1":
    F = max(1, n // 20)
    s.add_all([fam(i) for i in range(F)])
    s.add_all([LessonRecord(id=f"l{i}", version=1, deleted=False, term_id="t", date=today, duration=45, teacher_id="t",
        kind="x", course={}, cancelled=False, marked=True, original_lesson_id=None,
        marks=[{"family_id": f"o{j}", "child_id": "c", "mark": "x"} for j in range(5)]) for i in range(n)])
    s.commit(); cnt[0] = 0; t = time.time()
    for i in range(F): ev.family_deleted(s, {"family_id": f"f{i}"}, None)
    s.commit()
    print(f"lessons={n} families_deleted={F} queries={cnt[0]} seconds={time.time()-t:.3f}")
elif which == "S1-2":
    s.add_all([fam(0)]); s.add_all([inv(i, "f0") for i in range(n)]); s.commit(); cnt[0] = 0; t = time.time()
    r = routes.invoices(None, None, None, s)
    print(f"issued_invoices={n} rows={len(r)} queries={cnt[0]} seconds={time.time()-t:.3f}")
elif which == "S1-3":
    s.add(Instrument(id="in", number="1", kind="v"))
    s.add_all([Rental(id=f"r{i}", instrument_id="in", family_id="f", child_id="c", child_name="c", term_id="t",
        rented_on=today) for i in range(n)]); s.commit(); cnt[0] = 0; t = time.time()
    r = routes.instruments(None, s)
    print(f"rentals={n} rows={len(r['rentals'])} queries={cnt[0]} seconds={time.time()-t:.3f}")
elif which == "S1-4":
    s.add_all([fam(i) for i in range(n)]); s.add_all([inv(i, f"f{i}", old=True) for i in range(n)]); s.commit()
    cnt[0] = 0; t = time.time()
    invoicing.daily(s, today); s.commit()
    print(f"families={n} invoices={n} queries={cnt[0]} seconds={time.time()-t:.3f}")
