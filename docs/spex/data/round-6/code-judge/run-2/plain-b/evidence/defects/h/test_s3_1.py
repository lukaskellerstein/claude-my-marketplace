import time, tracemalloc, uuid
from datetime import date
from sqlalchemy import event
from sqlalchemy.orm import Session
from school import School, MON
import school_app.models as M
from st_common import db

def run(tmp_path, monkeypatch, n):
    s = School(tmp_path, monkeypatch)
    parent, child = s.enrol(MON, "14:00")          # eva's only student
    s.enrol(MON, "15:00", teacher=s.jan, instrument="violin", email="j@example.com", first="Jan1", room=s.plain)
    with s.w.use("school") as d:
        jslot = d.query(M.Slot).filter_by(teacher_id=s.jan.id).first()
        term, slot = jslot.term_id, jslot.id
        fam = M.Family(id=str(uuid.uuid4()), email="bulk@x.cz", parent_name="B")
        d.add(fam); d.flush()
        kids, ens = [], []
        for i in range(n):
            c = M.Child(id=str(uuid.uuid4()), family_id=fam.id, first_name=f"K{i}", last_name="L", birth_date=date(2015,1,1), photo_consent=None)
            kids.append(c)
            ens.append(M.Enrolment(id=str(uuid.uuid4()), child_id=c.id, slot_id=slot, term_id=term,
                                   start_date=date(2026,9,1), end_date=date(2026,9,2)))  # all ended long ago
        d.add_all(kids); d.flush(); d.add_all(ens); d.commit()
    loaded = [0]
    @event.listens_for(M.Enrolment, "load")
    def _l(t, ctx): loaded[0] += 1
    tracemalloc.start()
    t = time.perf_counter()
    r = s.w.call(s.eva, "GET", "school", "/teacher/students")
    el = time.perf_counter() - t
    peak = tracemalloc.get_traced_memory()[1]; tracemalloc.stop()
    print(f"RESULT enrolments_in_db={n+2} students_returned={len(r)} enrolment_rows_loaded={loaded[0]} time={el:.3f}s peak_mem={peak/1e6:.1f}MB")

def test_small(tmp_path, monkeypatch): run(tmp_path, monkeypatch, 100)
def test_large(tmp_path, monkeypatch): run(tmp_path, monkeypatch, 10000)
