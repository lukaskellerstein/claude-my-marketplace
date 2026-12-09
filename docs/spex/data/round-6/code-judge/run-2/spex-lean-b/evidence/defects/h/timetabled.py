"""The small school with a few families; students are looked up by first name."""

from school_setup import School


class Timetabled(School):
    """The small school with a few families; students are looked up by first name."""

    def build(self) -> "Timetabled":
        super().build()
        self.students: dict[str, str] = {}
        self.parents: dict[str, str] = {}
        self.families: dict[str, str] = {}
        for name, born in [("Anna", "2016-03-01"), ("Ben", "2015-03-01"), ("Cyril", "2014-03-01"),
                           ("Dan", "2008-03-01")]:
            family = self.office.post("/families", {
                "name": name, "parents": [{"name": f"P {name}", "email": f"{name}@example.test",
                                           "phone": "+420123"}],
                "students": [{"first_name": name, "last_name": "X", "birth_date": born}]})
            self.families[name] = family["id"]
            self.students[name] = family["students"][0]["id"]
            self.parents[name] = family["parents"][0]["id"]
        self.world.flush()
        return self

    def slot(self, course="violin", room="plain", teacher="t1", weekday=0, start="14:00",
             minutes=45, term=1) -> dict:
        return {"term_id": self.term(term)["id"], "course_id": self.courses[course],
                "teacher_id": self.teachers[teacher], "room_id": self.rooms[room],
                "weekday": weekday, "start": start, "minutes": minutes}

    def place(self, student="Anna", start_date="2026-09-01", expect=None, **slot) -> dict:
        return self.office.post("/places", {"student_id": self.students[student],
                                            "start_date": start_date, "slot": self.slot(**slot)},
                                expect=expect)

    def refused(self, student="Anna", **slot) -> str:
        return self.place(student, expect=422, **slot)["detail"]

    def lessons(self, place: dict) -> list[dict]:
        return self.office.get(f"/places/{place['id']}/lessons")
