import sys
from billed import Billed

def test_s1(world):
    world.at("2026-08-18T09:00")
    school = Billed(world).build()
    anna = school.place("Anna")
    school.office.post(f"/places/{anna['id']}/end", {"end_date": "2027-01-01"})
    school.office.post(f"/families/{school.families['Anna']}/left", {"date": "2027-01-31"})
    world.at("2027-03-01T09:00")
    new = school.place("Anna", start_date="2027-03-08", term=2)
    print("new place created:", new["id"])
    fam = school.office.get(f"/families/{school.families['Anna']}")
    print("family left_on after new place:", fam.get("left_on"))
    world.at("2028-01-31T06:00")
    world.jobs(); world.flush()
    r = school.office.http.get(f"/families/{school.families['Anna']}", headers={"X-Auth-Token": __import__("common.auth",fromlist=["x"]).make_token(school.office.principal, __import__("world").SECRET)}); print("GET family after job:", r.status_code); pl = school.office.http.get(f"/places/{new['id']}/lessons", headers={"X-Auth-Token": __import__("common.auth",fromlist=["x"]).make_token(school.office.principal, __import__("world").SECRET)}); print("GET lessons of the new active place:", pl.status_code)
    
