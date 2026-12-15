import pytest
from timetabled import Timetabled


@pytest.fixture
def school(world):
    world.at("2026-08-20T09:00")
    school = Timetabled(world).build()
    school.anna = school.place("Anna")
    school.ben = school.place("Ben", teacher="t2", room="piano")
    world.at("2026-09-08T09:00")
    world.flush()
    return school


def lesson(school, date):
    return [x for x in school.lessons(school.anna) if x["date"] == date][0]


def cancel(school, date, by="teacher"):
    school.office.post(f"/lessons/{lesson(school, date)['id']}/cancel", {"by": by})
    school.world.flush()


def choose(school, choices, expect=None):
    parent = school.world.client("messages", "parent", school.parents["Anna"])
    return parent.put("/my/choices", choices, expect=expect)


def mail(school, name="Anna"):
    return school.world.mail(f"{name.lower()}@example.test")


def test_010_a1_offer_cancellation_and_makeup_each_send_an_email(school):
    school.world.client("school", None).post("/public/apply", {
        "parent_name": "N", "email": "new@example.test", "phone": "+420999",
        "first_name": "Nela", "last_name": "N", "birth_date": "2016-01-01", "language": "en",
        "course_id": school.courses["violin"], "minutes": 45, "privacy": True})
    application = school.office.get("/applications")[0]
    school.office.post(f"/applications/{application['id']}/offer", {
        "student_id": application["student_id"], "start_date": "2026-09-14",
        "slot": school.slot(start="17:00")})
    cancel(school, "2026-09-14")
    teacher = school.world.client("school", "teacher", school.teachers["t1"])
    time = teacher.post("/makeup-times", {
        "course_id": school.courses["violin"], "room_id": school.rooms["plain"],
        "date": "2026-09-22", "start": "17:00", "minutes": 45})
    parent = school.world.client("school", "parent", school.parents["Anna"])
    right = parent.get("/my/makeups")["rights"][0]
    parent.post(f"/my/makeups/{right['id']}/book", {"lesson_id": time["id"]})
    school.world.flush()
    offer = [m for m in school.world.mail("new@example.test") if "A place for Nela" in m]
    assert offer and "Mondays at 17:00" in offer[0]
    texts = "\n".join(mail(school))
    assert "Zrušená lekce: Anna X, 14. 9. 2026" in texts
    assert "Náhradní lekce: Anna X, 22. 9. 2026" in texts
    assert school.world.sms() == []  # nothing on the day itself


def test_010_a2_a_same_day_cancellation_also_sends_a_text(school):
    cancel(school, "2026-09-21")
    assert school.world.sms() == []
    school.world.at("2026-09-14T08:00")
    cancel(school, "2026-09-14", "school")
    assert len(school.world.sms()) == 1 and "+420123" in school.world.sms()[0]


def test_010_a3_choices_but_never_for_invoices_reminders_and_sign_in(school):
    choose(school, {"cancellation": False, "cancellation_sms": False})
    for kind in ("invoice", "reminder", "sign_in"):
        choose(school, {kind: False}, expect=422)
    school.world.at("2026-09-14T08:00")
    cancel(school, "2026-09-14")
    assert mail(school) == [] and school.world.sms() == []
    choose(school, {"cancellation": True})
    cancel(school, "2026-09-21")
    assert len(mail(school)) == 1


def test_010_a4_one_email_to_a_teachers_a_courses_or_all_parents(school):
    school.office.post("/places", {"student_id": school.students["Anna"],
                                   "start_date": "2026-09-14",
                                   "slot": school.slot(weekday=2)})

    def send(scope, id_=None):
        return school.office.post("/broadcast", {
            "scope": scope, "id": id_, "subject": f"News {scope} {{x}}", "body": "Text {y}"})

    assert send("teacher", school.teachers["t1"]) == {"families": 1}
    assert send("course", school.courses["violin"]) == {"families": 2}
    assert send("all") == {"families": 4}
    school.world.flush()
    assert len([m for m in mail(school) if "News teacher {x}" in m and "Text {y}" in m]) == 1
    assert len([m for m in mail(school) if "News course" in m]) == 1
    assert len(mail(school, "Cyril")) == 1
    school.world.client("school", "teacher").post(
        "/broadcast", {"scope": "all", "subject": "x", "body": "y"}, expect=403)
