from school import School, OFFICE

def test_gap(tmp_path, monkeypatch):
    s = School(tmp_path, monkeypatch)
    s.post("/office/terms", {"school_year": "2027/28", "number": 1, "start": "2027-09-01", "end": "2028-01-31"})
    terms = s.w.call(OFFICE, "GET", "school", "/office/terms")["terms"]
    print("TERMS", [(t["school_year"], t["number"], t["start"], t["end"]) for t in terms])
    a = s.apply("gap@example.com", "Gap")
    s.post(f"/office/applications/{a}/trial", {"date": "2027-07-20", "start": "15:00",
           "teacher_id": s.eva.id, "room_id": s.piano})
    ls = s.lessons("2027-07-01", "2027-08-31")
    print("LESSONS", [(x["date"], x.get("kind"), x.get("term_id")) for x in ls])
    print("TERM_IDS", [(t["id"], t["start"]) for t in terms])
    assert False
