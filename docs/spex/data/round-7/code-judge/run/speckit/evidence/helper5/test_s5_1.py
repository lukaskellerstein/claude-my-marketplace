from datetime import timedelta
from tests.school import OFFICE, School
from tests.integration.test_joining import apply, confirm, listed, act

def test_s5_1(client, db):
    school = School(client)
    group = school.group(size_limit=2)
    apply(client, school, "a@example.test", course=school.group_course)
    confirm(db)
    (app,) = listed(client)
    lesson = school.lessons()[0]
    print("lesson before:", lesson["day"], lesson["start"], "students:", lesson["students"])
    r = act(client, app["id"], "trial", {"lesson_id": lesson["id"]})
    print("application after trial:", r["state"], r["trial"])
    lessons = school.lessons()
    print("participants per lesson before:", [len(x["students"]) for x in lessons][:3])
    ans = client.patch(f"/groups/{group['id']}", json={"teacher_id": school.teacher_b, "room_id": school.other_piano, "weekday": 2, "start": "17:00", "size_limit": 2}, headers=OFFICE)
    print("PATCH", ans.status_code, ans.text[:200])
    lessons = school.lessons()
    print("lessons after:", [(x["day"], x["start"], len(x["students"])) for x in lessons][:3])
    now = client.get("/applications", headers=OFFICE).json()[0]
    print("application after change:", now["state"], now["trial"])
    assert now["trial"] is not None
