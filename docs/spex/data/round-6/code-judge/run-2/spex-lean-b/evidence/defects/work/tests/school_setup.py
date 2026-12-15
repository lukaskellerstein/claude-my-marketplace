"""A small school that the tests of later specs build on."""

from world import World

OPEN = [{"weekday": d, "start": "13:00", "end": "20:00"} for d in range(5)] + [
    {"weekday": 5, "start": "09:00", "end": "13:00"}
]
YEAR = {
    "name": "2026/27",
    "term1_start": "2026-09-01",
    "term1_end": "2027-01-31",
    "term2_start": "2027-02-01",
    "term2_end": "2027-06-30",
}


class School:
    def __init__(self, world: World) -> None:
        self.world = world
        self.office = world.client("school", "office")
        self.director = world.client("school", "director")
        self.buildings: dict[str, str] = {}
        self.rooms: dict[str, str] = {}
        self.courses: dict[str, str] = {}
        self.teachers: dict[str, str] = {}
        self.year: dict = {}

    def build(self) -> "School":
        office = self.office
        for name, hours in [("main", OPEN), ("garden", OPEN[:4])]:
            building = office.post("/setup/buildings", {"name": name})
            self.buildings[name] = building["id"]
            office.put(f"/setup/buildings/{building['id']}/hours", hours)
        for name, building, capacity, piano, drum in [
            ("piano", "main", 4, True, False),
            ("plain", "main", 4, False, False),
            ("drums", "main", 3, False, True),
            ("hall", "main", 20, True, False),
            ("garden1", "garden", 6, True, False),
        ]:
            self.rooms[name] = office.post(
                "/setup/rooms",
                {"building_id": self.buildings[building], "name": name, "capacity": capacity,
                 "has_piano": piano, "is_drum": drum},
            )["id"]
        self.year = office.post("/setup/years", YEAR)
        office.post(
            f"/setup/years/{self.year['id']}/closures",
            {"name": "podzimní prázdniny", "start": "2026-10-29", "end": "2026-10-30"},
        )
        for instrument in ("piano", "violin", "drums"):
            self.courses[instrument] = office.post(
                "/setup/courses",
                {"kind": "individual", "name_cs": instrument, "name_en": instrument,
                 "instrument": instrument},
            )["id"]
        self.courses["theory"] = office.post(
            "/setup/courses",
            {"kind": "group", "name_cs": "Teorie 1", "name_en": "Theory 1", "price_group": "theory",
             "minutes": 45, "size_limit": 2, "min_age": 7, "max_age": 12},
        )["id"]
        for group, minutes, amount in [
            ("individual", 30, 5400), ("individual", 45, 7800), ("individual", 60, 10200),
            ("theory", 45, 2900),
        ]:
            self.director.put(
                f"/setup/years/{self.year['id']}/prices",
                {"price_group": group, "minutes": minutes, "amount": amount},
            )
        for key in ("t1", "t2"):
            self.teacher(key)
        world = self.world
        world.flush()
        return self

    def teacher(self, key: str) -> str:
        """A teacher account, who teaches everything everywhere, all opening hours."""
        from common.events import publish

        teacher_id = f"{key}-id"
        with self.world.apps["identity"].state.sessions.begin() as session:
            publish(
                session,
                "account.created",
                {"id": teacher_id, "email": f"{key}@example.test", "name": key.upper(),
                 "role": "teacher", "active": True, "language": "cs"},
            )
        self.world.flush()
        self.office.put(
            f"/teachers/{teacher_id}/courses",
            [{"course_id": c, "building_id": b}
             for c in self.courses.values() for b in self.buildings.values()],
        )
        self.office.put(
            f"/teachers/{teacher_id}/hours",
            [{**h, "building_id": b} for b in self.buildings.values()
             for h in (OPEN if b == self.buildings["main"] else OPEN[:4])],
        )
        self.teachers[key] = teacher_id
        return teacher_id

    def term(self, number: int = 1) -> dict:
        return self.year["terms"][number - 1]
