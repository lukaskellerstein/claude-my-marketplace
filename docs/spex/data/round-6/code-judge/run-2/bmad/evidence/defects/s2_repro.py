import sys, time, uuid, os
from datetime import date, datetime
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session
from app import models, invoicing, privacy
from app.models import *

base = os.environ["DATABASE_URL"].replace("postgresql+psycopg://", "postgresql+psycopg://")
admin = create_engine(base.rsplit("/", 1)[0] + "/postgres", isolation_level="AUTOCOMMIT")
with admin.connect() as c:
    c.execute(text('DROP DATABASE IF EXISTS repro_s2 WITH (FORCE)'))
    c.execute(text('CREATE DATABASE repro_s2'))
url = base.rsplit("/", 1)[0] + "/repro_s2"
eng = create_engine(url)
models.Base.metadata.create_all(eng)
from songthrush_common import erasure
try: erasure.Base.metadata.create_all(eng)
except Exception as e: print("erasure create:", e)

U = lambda: uuid.uuid4()
T1 = uuid.UUID(int=0xa1)
D = date(2026, 9, 1)
NOW = datetime(2026, 8, 1)

def fill(session, nfam, term_id=T1, uses=True, rentals=0, terms=0):
    inst = Instrument(id=U(), number="V1", kind="violin", size="4/4", condition="ok", state="available")
    session.add(inst); session.flush()
    session.add(RentalPrices(id=1, rent=900, deposit=2000)) if not session.get(RentalPrices, 1) else None
    for i in range(nfam):
        f = U()
        session.add(Family(family_id=f, name=f"Fam{i}", parent_name=f"Par{i}", email="a@b.c", phone="1", language="cs", address="x", status="active", version=1))
        session.add(Enrolment(enrolment_id=U(), family_id=f, student_id=U(), student_name=f"Kid{i}", term_id=term_id, term_name="t", term_start=D, term_end=date(2027,1,31), year_name="2026/27", term_number=1, course_id=U(), course_name="c", course_name_cs="c", course_name_en="c", kind="individual", term_price=5400, lessons_total=18, lessons_billable=18, status="active", end_date=None, version=1))
        if uses:
            cid = U()
            session.add(Credit(id=cid, lesson_id=U(), family_id=f, student_name=f"Kid{i}", course_name_cs="c", course_name_en="c", lesson_date=D, amount=300, term_id=term_id, received_at=NOW))
            session.flush()
            session.add(CreditUse(id=U(), credit_id=cid, invoice_id=None, amount=100, note="n", used_on=D))
        inv = U()
        session.add(Invoice(id=inv, year=2026, seq=i+1, number=f"2026-{i+1:04d}", variable_symbol=f"2026{i+1:04d}", family_id=f, term_id=term_id, issued_on=D, due_on=D, total=5400, family_name=f"Fam{i}", parent_name=f"Par{i}", address="x", term_name_cs="t", term_name_en="t", account_name="a", account_number="1", created_at=NOW))
        if i % 500 == 499: session.flush()
    session.flush()
    for t in range(terms):
        session.add(Term(term_id=uuid.UUID(int=0x1000+t), year_name="y", number=1, starts_on=date(2000+t%25, 1, 1), ends_on=date(2000+t%25, 6, 1), version=1))
    for r in range(rentals):
        session.add(Rental(id=U(), instrument_id=inst.id, family_id=U(), student_id=U(), student_name=f"R{r}", term_id=T1, term_start=D, term_name_cs="t", term_name_en="t", rented_on=D, returned_on=None, returned_good=None, created_at=NOW))
    session.commit()

def clear():
    with eng.begin() as c:
        c.execute(text("TRUNCATE families, enrolments, invoices, invoice_lines, credits, credit_uses, rentals, instruments, terms, payments, bank_rows CASCADE"))

def timeit(fn):
    t = time.perf_counter(); fn(); return time.perf_counter() - t

which = sys.argv[1]
if which == "s2-1":
    for n in (int(sys.argv[2]), int(sys.argv[3])):
        clear()
        with Session(eng) as s:
            fill(s, n)
            plans = []
            dt = timeit(lambda: plans.append(invoicing.plan_term(s, T1)))
            print(f"S2-1 families={n} credit_uses={n} plan_term: {dt:.3f}s plans={len(plans[0][0])}")
elif which == "s2-2":
    for terms, rentals in ((int(sys.argv[2]), int(sys.argv[3])), (int(sys.argv[4]), int(sys.argv[5]))):
        clear()
        with Session(eng) as s:
            fill(s, 3, uses=True, rentals=rentals, terms=terms)
            dt = timeit(lambda: invoicing.credit_rows(s))
            print(f"S2-2 terms={terms+1} rentals={rentals} credit_rows: {dt:.3f}s")
elif which == "s2-3":
    for n in (int(sys.argv[2]), int(sys.argv[3])):
        clear()
        with Session(eng) as s:
            fill(s, n, uses=False)
            fid = s.scalars(text("select family_id from families limit 1")).first()
            dt = timeit(lambda: privacy.bank_rows_of(s, fid))
            print(f"S2-3 families={n} (invoices={n}, enrolments={n}) bank_rows_of one family: {dt:.4f}s")
