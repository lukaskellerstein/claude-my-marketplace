from common_repro import *

w, s = setup()
public = w.client("school", None)
print("POST /public/apply without sign-in, first_name='Anna\\nX':", public.post("/public/apply", {
    "parent_name": "Eve", "email": "eve@example.test", "phone": "+420999", "first_name": "Anna\nX",
    "last_name": "Z", "birth_date": "2016-01-01", "course_id": s.courses["violin"], "minutes": 45, "privacy": True}))
w.flush()
app = [a for a in s.office.get("/applications") if "\n" in a["student"]][0]
s.office.post(f"/applications/{app['id']}/offer", {"student_id": app["student_id"], "slot": s.slot(), "start_date": "2026-09-01"})
for attempt in range(1, 5):
    print("delivery", attempt, pump(w))
print("another parent asks for a sign-in link / office mails all parents")
before = len(w.mail())
s.office.post("/broadcast", {"scope": "all", "subject": "Hello", "body": "text"})
w.client("identity", None).post("/links", {"email": "Ben@example.test"}, expect=None) if False else None
for attempt in range(5, 8):
    print("delivery", attempt, pump(w))
print(stuck_on(w, "messages"))
print("emails written before the broadcast:", before, "after:", len(w.mail()))

print("\n--- second case: broadcast subject with a line break ---")
w, s = setup()
w.flush()
before = len(w.mail())
print(s.office.post("/broadcast", {"scope": "all", "subject": "Hello\nthere", "body": "text"}))
for attempt in range(1, 4):
    print("delivery", attempt, pump(w))
s.office.post("/broadcast", {"scope": "all", "subject": "Fine subject", "body": "text"})
pump(w, 3)
print(stuck_on(w, "messages"))
print("emails before:", before, "after:", len(w.mail()))
