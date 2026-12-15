from datetime import date
from school import OFFICE, School, TUE
from st_common.auth import User


def test_s2_1_free_time_on_holiday(tmp_path, monkeypatch):
    s = School(tmp_path, monkeypatch)
    # 2026-09-28 is a Monday and a Czech public holiday; 2026-10-29 is inside the autumn break
    for day in ("2026-09-28", "2026-10-29"):
        r = s.w.call(s.eva, "POST", "school", "/teacher/free-times",
                     json={"room_id": s.piano, "date": day, "start": "17:00", "duration": 30})
        print("S2-1 free time accepted on", day, r)


def test_s2_2_move_group_lesson_to_holiday(tmp_path, monkeypatch):
    s = School(tmp_path, monkeypatch)
    w = s.w
    course = s.post("/office/group-courses", {"name_cs": "Soubor", "name_en": "Ensemble", "kind": "theory",
                                              "duration": 60, "capacity": 4, "age_min": 6, "age_max": 20})["id"]
    s.post("/office/slots", {"term_id": s.term1, "group_course_id": course, "teacher_id": s.eva.id,
                             "room_id": s.plain, "weekday": TUE, "start": "16:00"})
    slot = w.call(OFFICE, "GET", "school", f"/office/timetable?term_id={s.term1}")[0]["id"]
    app = s.apply("g@example.com", "Gita", group=course)
    s.post(f"/office/applications/{app}/offer", {"term_id": s.term1, "start_date": "2026-09-01", "slot_id": slot})
    parent = s.parent("g@example.com")
    s.post(f"/family/offers/{s.portal(parent)['offers'][0]['id']}/accept", user=parent)
    lesson = s.lessons("2026-09-01", "2026-09-01")[0]
    s.post(f"/office/lessons/{lesson['id']}/cancel", {"by": "teacher"})
    r = s.post(f"/office/lessons/{lesson['id']}/move",
               {"date": "2026-09-28", "start": "16:00", "room_id": s.plain, "teacher_id": s.eva.id})
    print("S2-2 move accepted to holiday 2026-09-28:", r)
    print([ (x["date"], x["kind"]) for x in s.lessons("2026-09-28", "2026-09-28")])
    msgs = w.call(OFFICE, "GET", "messages", "/office/messages")
    print("S2-2 messages:", [(m["category"], m["subject"]) for m in msgs if m["category"] in ("moved", "lesson_moved") or "mov" in m["category"]])


def test_s2_3_trial_before_term(tmp_path, monkeypatch):
    s = School(tmp_path, monkeypatch)  # now = 2026-08-17; term 1 starts 2026-09-01; no break covers Aug 25
    app = s.apply("t@example.com", "Tom", instrument="piano")
    r = s.post(f"/office/applications/{app}/trial",
               {"date": "2026-08-25", "start": "14:00", "teacher_id": s.eva.id, "room_id": s.piano, "duration": 30})
    print("S2-3 trial accepted on 2026-08-25 (summer gap, term1 starts 2026-09-01):", r)
    x = s.lessons("2026-08-01", "2026-08-31")
    print("lessons:", [(l["date"], l["kind"], l.get("term_id")) for l in x], "term1 id:", s.term1)
