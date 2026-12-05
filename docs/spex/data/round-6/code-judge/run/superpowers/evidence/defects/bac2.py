from bac_common import *
from school_world import D, T, TUE, World, at
from st_school import joining, models

sdb = db("school", models)
with sdb.session() as s:
    w = World(s)
    e = w.enrol().id
    app2 = w.apply(child="Bara", email="b@example.com").id
c = office(sdb)


def show(label):
    slots = call(c, "GET", f"/api/school/slots?term_id={w.t1.id}")
    print(label, "slots:", [(x["weekday"], x["start"], x["room_name"], x["students"]) for x in slots])
    rooms = call(c, "GET", f"/api/school/stats?term_id={w.t1.id}")
    rooms = rooms.get("rooms") or rooms
    print(label, "room P1:", [r for r in rooms if r["name"] == "P1"])


at(D(2026, 9, 16))  # two Tuesday lessons have passed
show("before end:")
call(c, "POST", f"/api/school/enrolments/{e}/end", json={"last_day": "2026-09-20"})
show("after end:")
call(c, "POST", f"/api/school/applications/{app2}/offer-individual",
     json={"term_id": w.t1.id, "teacher_id": w.anna.id, "room_id": w.piano.id, "weekday": TUE, "start": "15:00", "starts": "2026-09-22"})
show("same time given to another student:")
