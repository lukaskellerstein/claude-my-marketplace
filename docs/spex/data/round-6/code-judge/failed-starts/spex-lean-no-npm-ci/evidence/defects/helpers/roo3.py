from repro import *
s = school()
p = s.place("Anna"); s.drafts()
print("draft:", inv(s, "Anna"))
ended = s.office.post(f"/places/{p['id']}/end", {"end_date": "2026-08-18"}); s.world.flush()
print("place:", ended["status"], "end_date", ended["end_date"], "; lessons left:", len(s.lessons(p)))
print("draft after ending:", inv(s, "Anna"))
print("send:", s.send())
print("sent:", inv(s, "Anna"))
