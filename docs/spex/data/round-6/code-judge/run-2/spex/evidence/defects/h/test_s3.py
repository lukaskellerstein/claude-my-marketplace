import sys, time, os
sys.path.insert(0, "/Users/lukaskellerstein/.cache/spex-bench/round-6/judge-2/spex/clean/backend/tests")
from conftest import *  # noqa
from test_007_next_term import *  # noqa
from datetime import date
from songthrush.school.models import Family, Student, Place, WeeklyLesson
from sqlalchemy import select

def test_s3(term):
    term.solo()
    term.now_is("2031-01-06T10:00")
    assert term.open().status_code == 200
    novak = term.sign_in_parent("novak@example.com")
    N = int(os.environ["N"])
    with term.world.db("school") as db:
        w = db.scalars(select(WeeklyLesson)).first()
        for i in range(N):
            f = Family(account_id=f"acc-{i}", email=f"f{i}@x.cz", name=f"F{i}", phone="1", language="cs")
            db.add(f); db.flush()
            s = Student(family_id=f.id, name=f"kid {i}", birth_date=date(2018,1,1), photo=False)
            db.add(s); db.flush()
            db.add(Place(weekly_id=w.id, student_id=s.id, starts_on=date(2030,9,2)))
    ts = []
    for _ in range(3):
        t = time.perf_counter(); r = novak.get("/api/school/my/confirmations"); ts.append(time.perf_counter()-t)
        assert r.status_code == 200
    print(f"RESULT families={N} one parent GET my/confirmations best of 3 = {min(ts):.3f}s places_returned={len(r.json())}")
