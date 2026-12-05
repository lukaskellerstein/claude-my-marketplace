import tempfile
from common_setup import *
out = tempfile.mkdtemp()
A = family(["parent@example.test"]); B = family(["parent@example.test"])
def cancel(f, eid):
    data = {"by": "teacher", "same_day": False, "families": [f], "lessons": [{"lesson_id": str(uuid.uuid4()),
        "day": "2027-01-10", "start": "15:00", "course_cs": "Klavir", "course_en": "Piano", "teacher": "T",
        "students": [{"family_id": f, "name": "Kid"}]}]}
    testing.deliver(db, shared, lessons.cancelled, "lessons_cancelled", data, event_id=eid)
cancel(A, "eA"); cancel(B, "eB"); deliver(out)
names = {A: "A", B: "B"}
def show(t):
    print(t)
    print("  rows :", sorted((names[r[0]], r[1], r[2]) for r in rows()))
    print("  files:", files(out))
    print("  B export messages:", len(privacy.exporter(db)({"family_id": B})["messages"]))
print("A =", A, "\nB =", B)
show("before erasing A")
testing.deliver(db, shared, privacy.family_erased(out), "family_erased", {"family_id": A})
show("after erasing A")
