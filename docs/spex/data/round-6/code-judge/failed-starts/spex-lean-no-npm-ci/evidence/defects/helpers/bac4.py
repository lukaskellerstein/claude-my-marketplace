from common_repro import *

w, s = setup("2026-09-01T10:00")

def attendance(label, places):
    by_date = {}
    for name, p in places:
        for l in s.lessons(p):
            by_date.setdefault(l["date"], []).append(name)
    print(label, {d: n for d, n in sorted(by_date.items()) if d <= "2026-10-20"})

print("individual violin time")
a = s.place("Anna")
print(" end Anna:", s.office.post(f"/places/{a['id']}/end", {"end_date": "2026-10-15"}))
b = s.office.post("/places", {"student_id": s.students["Ben"], "slot_id": a["slot_id"], "start_date": "2026-09-07"})
print(" add Ben to the same slot from 2026-09-07 ->", b["status"])
attendance(" individual lessons:", [("Anna", a), ("Ben", b)])

print("group theory, size limit 2")
g1 = s.place("Anna", course="theory", teacher="t2", room="hall", weekday=2)
g2 = s.office.post("/places", {"student_id": s.students["Ben"], "slot_id": g1["slot_id"], "start_date": "2026-09-01"})
r = s.office.post("/places", {"student_id": s.students["Cyril"], "slot_id": g1["slot_id"], "start_date": "2026-09-01"}, expect=422)
print(" Cyril while group is full:", r)
s.office.post(f"/places/{g1['id']}/end", {"end_date": "2026-10-15"})
g3 = s.office.post("/places", {"student_id": s.students["Cyril"], "slot_id": g1["slot_id"], "start_date": "2026-09-01"})
print(" after ending Anna from 2026-10-15, Cyril from 2026-09-01 ->", g3["status"])
attendance(" group lessons:", [("Anna", g1), ("Ben", g2), ("Cyril", g3)])
