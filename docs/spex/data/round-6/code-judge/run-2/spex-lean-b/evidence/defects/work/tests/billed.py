"""A school with a billing office, for the tests of invoices and payments."""

from timetabled import Timetabled


class Billed(Timetabled):
    def build(self) -> "Billed":
        super().build()
        self.money = self.world.client("billing", "office")
        return self

    def siblings(self) -> dict:
        """One family with three children, aged ten, eleven and twelve."""
        names = [("Ema", "2016-01-01"), ("Filip", "2015-01-01"), ("Gita", "2014-01-01")]
        family = self.office.post("/families", {
            "name": "Trio", "parents": [{"name": "T", "email": "trio@example.test"}],
            "students": [{"first_name": n, "last_name": "T", "birth_date": b} for n, b in names]})
        for student in family["students"]:
            self.students[student["first_name"]] = student["id"]
        self.families["Trio"] = family["id"]
        self.parents["Trio"] = family["parents"][0]["id"]
        return family

    def drafts(self, term: int = 1) -> dict:
        self.world.flush()
        return self.money.post("/invoices/drafts", {"term_id": self.term(term)["id"]})

    def send(self, term: int = 1) -> dict:
        result = self.money.post("/invoices/send", {"term_id": self.term(term)["id"]})
        self.world.flush()
        return result

    def invoices(self, family: str = "", status: str = "") -> list[dict]:
        items = self.money.get(f"/invoices?status={status}")
        wanted = self.families.get(family)
        found = [i for i in items if not wanted or i["family_id"] == wanted]
        return sorted(found, key=lambda i: i["number"] or "")

    def amounts(self, invoice: dict) -> list[tuple[str, int]]:
        return [(x["kind"], x["amount"]) for x in invoice["lines"]]
