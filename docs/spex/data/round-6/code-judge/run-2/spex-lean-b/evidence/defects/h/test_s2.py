from test_014_pay import school, lessons, mark_all, rates  # noqa

def test_s2_1(school):
    rates(school)
    mark_all(school, marks=("not_excused",))   # every Sept lesson marked, none attended
    school.money.post("/months/2026-09/close"); school.world.flush()
    school.world.at("2026-10-01T09:00")
    t1 = school.teachers["t1"]
    oct = [x for x in school.office.get("/timetable?week_of=2026-10-05") if x["teacher_id"] == t1] if False else school.office.get("/timetable?week_of=2026-10-05")
    print("OCT before:", [(x["date"], x["status"]) for x in oct])
    # back-dated report: starts 2026-09-28 (closed Sept), ends 2026-10-12
    print("SEPT lessons:", [(x["date"], x["status"], x["teacher_id"]==t1, [s["mark"] for s in x["students"]]) for x in lessons(school)])
    r = school.office.post(f"/teachers/{t1}/ill", {"first": "2026-09-28", "last": "2026-10-12"}, expect=422)
    print("ILL response:", r)
    oct = school.office.get("/timetable?week_of=2026-10-05")
    print("OCT after:", [(x["date"], x["status"]) for x in oct])
    school.world.flush()
    print("notify events:", [e["kind"] for e in school.world.events("notify")])
