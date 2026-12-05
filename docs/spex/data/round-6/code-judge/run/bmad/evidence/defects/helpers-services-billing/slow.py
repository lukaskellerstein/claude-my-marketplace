"""Seeds a throwaway database and times the billing app's own HTTP endpoints."""
import sys, time, uuid
from datetime import date, timedelta

sys.path.insert(0, "/srv")
from fastapi.testclient import TestClient
from sqlalchemy import event, insert, text

from app.config import Settings
from app.main import build_app
from app.models import (Credit, CreditUse, Enrolment, Family, Instrument, Invoice,
                        InvoiceLine, Rental, RentalPrices, Term)
from songthrush_common import clock, testing
from songthrush_common.db import Database
from songthrush_common.migrations import run_migrations

url = testing.fresh_database("repro_billing")
run_migrations(url, "/srv/migrations")
settings = Settings(database_url=url, nats_url=testing.UNREACHABLE_NATS)
db = Database(url)
U = lambda: uuid.uuid4()


def bulk(s, model, rows):
    for i in range(0, len(rows), 2000):
        s.execute(insert(model), rows[i:i + 2000])


def seed(terms, families, uninvoiced_last, rentals_on=True):
    """Every family: per term one enrolment, one used credit; invoiced except in the
    last term when uninvoiced_last. With rentals_on one returned rental per term."""
    testing.clean_tables(db)
    fams = [U() for _ in range(families)]
    rows = {m: [] for m in (Family, Term, Enrolment, Instrument, Rental, Invoice, InvoiceLine, Credit, CreditUse)}
    for i, f in enumerate(fams):
        rows[Family].append(dict(family_id=f, name=f"F{i}", parent_name="P", email=f"{i}@x.test",
            phone="1", language="cs", address="A", status="active", version=1))
        rows[Instrument].append(dict(id=U(), number=f"V-{i}", kind="violin", size="3/4",
            condition="ok", state="available"))
    seq = 0
    for t in range(terms):
        term = U()
        start = date(1900, 1, 1) + timedelta(days=182 * t)
        rows[Term].append(dict(term_id=term, year_name=f"y{t}", number=1, starts_on=start,
            ends_on=start + timedelta(days=150), version=1))
        for i, f in enumerate(fams):
            student, enrolment = U(), U()
            rows[Enrolment].append(dict(enrolment_id=enrolment, family_id=f, student_id=student,
                student_name="S", term_id=term, term_name="t", term_start=start,
                term_end=start + timedelta(days=150), year_name=f"y{t}", term_number=1,
                course_id=U(), course_name="c", course_name_cs="c", course_name_en="c",
                kind="individual", term_price=7800, lessons_total=19, lessons_billable=19,
                status="active", end_date=None, version=1))
            invoiced = not (uninvoiced_last and t == terms - 1)
            rental = U()
            if rentals_on:
                rows[Rental].append(dict(id=rental, instrument_id=rows[Instrument][i]["id"], family_id=f,
                    student_id=student, student_name="S", term_id=term, term_start=start,
                    term_name_cs="t", term_name_en="t", rented_on=start,
                    returned_on=start + timedelta(days=150), returned_good=True))
            if not invoiced:
                continue
            seq += 1
            inv = U()
            rows[Invoice].append(dict(id=inv, year=2000, seq=seq, number=f"N{seq}",
                variable_symbol=f"V{seq}", family_id=f, term_id=term, issued_on=start,
                due_on=start, total=7800, family_name="F", parent_name="P", address="A",
                term_name_cs="t", term_name_en="t", account_name="a", account_number="1"))
            line = dict(invoice_id=inv, student_id=student, student_name="S", course_name_cs="c",
                course_name_en="c", lesson_date=None, term_price=None, lessons_total=None,
                lessons_billable=None, enrolment_id=None, rental_id=None, rent_term_id=None)
            rows[InvoiceLine].append({**line, "id": U(), "position": 1, "kind": "course",
                "enrolment_id": enrolment, "term_price": 7800, "lessons_total": 19,
                "lessons_billable": 19, "amount": 7800})
            if rentals_on:
                rows[InvoiceLine].append({**line, "id": U(), "position": 2, "kind": "rent",
                    "rental_id": rental, "rent_term_id": term, "amount": 900})
            credit = U()
            rows[Credit].append(dict(id=credit, lesson_id=U(), family_id=f, student_name="S",
                course_name_cs="c", course_name_en="c", lesson_date=start, amount=400, term_id=term))
            rows[CreditUse].append(dict(id=U(), credit_id=credit, invoice_id=inv, amount=400,
                note=None, used_on=start))
    with db.session() as s:
        s.add(RentalPrices(id=1, rent=900, deposit=2000)) if s.get(RentalPrices, 1) is None else None
        for model, r in rows.items():
            if r:
                bulk(s, model, r)
    with db.engine.begin() as c:
        c.execute(text("ANALYZE"))
    return rows, {m.__tablename__: len(r) for m, r in rows.items()}


app = build_app(settings)
queries = [0]
event.listen(app.state.db.engine, "before_cursor_execute", lambda *a: queries.__setitem__(0, queries[0] + 1))
http = TestClient(app)


def call(method, path, runs, **kw):
    out = []
    for _ in range(runs):
        queries[0] = 0
        t0 = time.perf_counter()
        r = http.request(method, path, headers=testing.headers("office"), **kw)
        dt = time.perf_counter() - t0
        assert r.status_code == 200, (r.status_code, r.text[:500])
        out.append((round(dt, 3), queries[0], len(r.content)))
    return out


which = sys.argv[1]
if which == "ser1":
    for terms, fams in [(2, 20), (20, 200)] + ([(200, 20)] if "alt" in sys.argv else []):
        _, counts = seed(terms, fams, "open" in sys.argv)
        print(f"terms={terms} families={fams} rows={counts}", flush=True)
        call("GET", "/credits", 1)
        print("  GET /credits  (seconds, queries, bytes) x3:", call("GET", "/credits", 3), flush=True)
else:
    for n in [int(a) for a in sys.argv[2:]]:
        rows, _ = seed(1, n, False, rentals_on=False)
        # N families to invoice: one more, not yet invoiced, enrolment each; the N used credits stay.
        extra = [{**e, "enrolment_id": U(), "student_id": U()} for e in rows[Enrolment]]
        with db.session() as s:
            bulk(s, Enrolment, extra)
        with db.engine.begin() as c:
            c.execute(text("ANALYZE"))
        term = rows[Term][0]["term_id"]
        print(f"N={n}: families to invoice={n}, credits with a use={len(rows[CreditUse])}", flush=True)
        call("GET", "/invoices/preview", 1, params={"term_id": str(term)})
        print("  GET /invoices/preview (seconds, queries, bytes):",
              call("GET", "/invoices/preview", 3, params={"term_id": str(term)}), flush=True)
