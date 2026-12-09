import sys, tempfile, pathlib
sys.path[:0]=["/Users/lukaskellerstein/.cache/spex-bench/round-6/judge-2/spex-lean/clean/backend","/Users/lukaskellerstein/.cache/spex-bench/round-6/judge-2/spex-lean/clean/backend/tests"]
from world import World
from timetabled import Timetabled
def mk():
    w=World(pathlib.Path(tempfile.mkdtemp())); w.at("2026-08-20T09:00"); return Timetabled(w).build()
print("== S3-1")
s=mk()
p=s.place("Anna")
print("Anna place", p["id"], p["status"], "slot", p["slot_id"])
r=s.office.post(f"/places/{p['id']}/end",{"end_date":"2026-10-01"})
print("end ->", r["status"], r["end_date"])
p2=s.office.post("/places",{"student_id":s.students["Ben"],"slot_id":p["slot_id"]},expect=None)
print("Ben joins same individual slot:", p2["status"], p2["start_date"])
ls=s.office.get("/timetable?week_of=2026-09-07")
for l in ls: print(l)
