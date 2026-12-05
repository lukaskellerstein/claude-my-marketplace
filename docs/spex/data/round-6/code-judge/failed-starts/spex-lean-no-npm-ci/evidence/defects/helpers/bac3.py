from common_repro import *

w, s = setup("2026-08-20T10:00")
fid, sid = s.families["Anna"], s.students["Anna"]
print("mark left:", s.office.post(f"/families/{fid}/left", {"date": "2026-08-20"})["left_on"])
w.at("2027-05-10T10:00")
print("parent applies again:", w.client("school", None).post("/public/apply", {
    "parent_name": "P Anna", "email": "anna@example.test", "phone": "+420123", "first_name": "Anna",
    "last_name": "X", "birth_date": "2016-03-01", "course_id": s.courses["violin"], "minutes": 45, "privacy": True}))
s.year = s.office.post("/setup/years", {"name": "2027/28", "term1_start": "2027-09-01", "term1_end": "2028-01-31",
    "term2_start": "2028-02-01", "term2_end": "2028-06-30"})
place = s.place("Anna", start_date="2027-09-01")
w.flush()
fam = s.office.get(f"/families/{fid}")
print("new place:", place["status"], place["start_date"], "| family.left_on still:", fam["left_on"])
print("lessons of the place:", len(s.lessons(place)))
w.at("2027-08-25T03:00")
print("run the daily jobs on", "2027-08-25")
w.jobs()
print("GET family:", s.office.get(f"/families/{fid}", expect=404))
print("lessons of the new place now:", len(s.lessons(place)))
print("family.deleted events:", [e["id"] == fid for e in w.events("family.deleted")])
print("billing families with Anna:", [f for f in s.money.get("/families") if f["name"] == "Anna"])
