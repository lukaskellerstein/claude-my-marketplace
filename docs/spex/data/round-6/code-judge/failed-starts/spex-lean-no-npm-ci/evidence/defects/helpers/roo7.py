from repro import *
def run(label, kw, first, second_students):
    s = school()
    places = [s.place(first[0], **kw)]
    slot = places[0]["slot_id"]
    places += [s.office.post("/places", {"student_id": s.students[n], "slot_id": slot,
               "start_date": "2026-09-01"}) for n in first[1:]]
    def join(n, expect=None):
        return s.office.post("/places", {"student_id": s.students[n], "slot_id": slot,
                             "start_date": "2026-09-01"}, expect=expect)
    print(f"--- {label}")
    print("while full, join is refused:", join(second_students, expect=422)["detail"])
    e = s.office.post(f"/places/{places[0]['id']}/end", {"end_date": "2026-11-01"})
    print("ended", first[0], "with end_date", e["end_date"])
    new = join(second_students)
    print("join", second_students, "->", new["status"], "from", new["start_date"])
    everyone = places + [new]
    dates = {}
    for p, n in zip(everyone, first + [second_students]):
        for l in s.lessons(p):
            dates.setdefault(l["date"], []).append(n)
    for d in sorted(dates)[:3]: print("  lesson", d, "students:", dates[d])
    most = max(len(v) for v in dates.values())
    print("  lessons with more than the limit:", sum(len(v) > len(first) for v in dates.values()), "max students:", most)
run("individual violin lesson (limit 1)", {}, ["Anna"], "Ben")
run("theory group, size_limit 2", {"course": "theory"}, ["Anna", "Ben"], "Cyril")
