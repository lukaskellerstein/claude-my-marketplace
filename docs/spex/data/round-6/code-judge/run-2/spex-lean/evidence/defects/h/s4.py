import sys, tempfile, pathlib
sys.path[:0]=["/Users/lukaskellerstein/.cache/spex-bench/round-6/judge-2/spex-lean/clean/backend","/Users/lukaskellerstein/.cache/spex-bench/round-6/judge-2/spex-lean/clean/backend/tests"]
from world import World
from timetabled import Timetabled
w=World(pathlib.Path(tempfile.mkdtemp())); w.at("2026-09-20T09:00"); s=Timetabled(w).build()
p=s.place("Anna", start_date="2026-10-05")
print("place", p["status"], "start", p["start_date"], "lessons", len(s.lessons(p)))
r=s.office.post(f"/places/{p['id']}/end",{"end_date":"2026-01-01"})
print("end with end_date 2026-01-01 (before start, in the past) ->", r["status"], "start", r["start_date"], "end", r["end_date"])
print("lessons left for student:", len(s.lessons(p)))
print("slots with that id still exist:", [x["id"] for x in s.office.get("/slots")] if False else "")
