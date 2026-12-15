import sys, os
B="/Users/lukaskellerstein/.cache/spex-bench/round-6/judge-2/plain/clean/backend"
for p in ["tests","common","identity","school","billing","messages"]: sys.path.insert(0,f"{B}/{p}")
sys.dont_write_bytecode=True
from datetime import date, datetime, timezone
import pytest
from school import School, OFFICE, TERM1
from school_app.models import Family, Application, Term
from school_app import main as smain

def test_s2_1(tmp_path, monkeypatch):
    s = School(tmp_path, monkeypatch)
    with s.w.use("school") as db:
        db.add(Family(id="f1", email="old@example.com", parent_name="Old")); db.flush()
        mk = lambda i, fam: Application(id=i, family_id=fam, parent_name="Old", email="old@example.com", first_name="A", last_name="B",
              birth_date=date(2016,1,1), instrument="piano", duration=30, status="closed", closed_at=datetime(2024,1,1,tzinfo=timezone.utc))
        db.add(mk("a1","f1")); db.flush(); db.add(mk("a2",None)); db.commit()
    with s.w.use("school") as db:
        print("before", [(a.id,a.family_id) for a in db.query(Application)])
        smain.daily(db, date(2026,12,6))
        db.commit()
    print("daily finished")

def test_s2_2(tmp_path, monkeypatch):
    s = School(tmp_path, monkeypatch)
    # term 2 of 2026/27 has no slots; set number to 1 (term 1 exists), dates not overlapping
    r = s.w.call(OFFICE,"PATCH","school",f"/office/terms/{s.term2}", expect=200, json={"school_year":"2026/27","number":1,"start":"2027-02-01","end":"2027-06-30"})
    print(r)
