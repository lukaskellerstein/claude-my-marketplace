from repro import *
from sqlalchemy import select
from school.models import Family, Place, Student, Lesson
from billing.models import Family as BFamily
s = school()
fam = s.families["Anna"]
print("mark left 2025-10-15:", s.office.post(f"/families/{fam}/left", {"date": "2025-10-15"})["left_on"])
p = s.place("Anna")                      # the family came back: new place, active
s.world.flush()
def state(label):
    with s.world.apps["school"].state.sessions() as db:
        f = db.get(Family, fam); pl = db.get(Place, p["id"])
        print(label, "| family:", f and (f.name, "left_on=" + str(f.left_on)), "| place:", pl and pl.status,
              "| student:", bool(db.get(Student, s.students["Anna"])))
    with s.world.apps["billing"].state.sessions() as db:
        f = db.get(BFamily, fam)
        print(label, "| billing parents:", f and f.parents)
state("after return")
s.world.at("2026-10-16T06:00")           # one year after the old leaving date, mid-term
s.world.jobs()
state("after daily job 2026-10-16")
