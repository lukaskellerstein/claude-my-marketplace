import json

import pytest
from billed import Billed
from fastapi.testclient import TestClient
from world import SECRET

from common.auth import HEADER, Principal, make_token


@pytest.fixture
def school(world):
    world.at("2026-08-18T09:00")
    school = Billed(world).build()
    school.anna = school.place("Anna")  # with t1
    school.ben = school.place("Ben", teacher="t2", start="16:00")
    school.drafts()
    school.send()
    return school


def note(school, place, text):
    lesson = school.lessons(place)[0]
    school.office.put(
        f"/lessons/{lesson['id']}/students/{lesson['students'][0]['student_id']}",
        {"note": text})
    school.world.flush()


def test_016_a1_a_teacher_gets_only_own_students(school):
    note(school, school.anna, "scales for Anna")
    note(school, school.ben, "bow hold for Ben")
    school.world.at("2026-09-01T09:00")
    teacher = school.world.client("school", "teacher", school.teachers["t2"])
    [mine] = teacher.get("/my/students")
    assert mine["name"] == "Ben X" and mine["parents"][0]["email"] == "ben@example.test"
    assert mine["parents"][0]["phone"] and [n["note"] for n in mine["notes"]] == [
        "bow hold for Ben"]
    # Everything a teacher can read, in every service.
    seen, who = [], Principal(school.teachers["t2"], "teacher", "t2@songthrush.example")
    headers = {HEADER: make_token(who, SECRET)}
    query = {"week_of": "2026-09-07", "since": "2026-08-01", "until": "2027-06-30",
             "term_id": school.term()["id"]}
    for app in school.world.apps.values():
        client = TestClient(app, raise_server_exceptions=False)
        for path, operations in app.openapi()["paths"].items():
            if "get" in operations and "{" not in path and not path.startswith("/internal"):
                response = client.get(path, headers=headers, params=query)
                seen.append(json.dumps(response.json(), ensure_ascii=False))
    everything = "".join(seen)
    assert "Ben X" in everything
    for hidden in ("Anna X", "anna@example.test", "scales for Anna", "Cyril"):
        assert hidden not in everything
    other = school.lessons(school.anna)[0]
    teacher.put(f"/lessons/{other['id']}/students/{school.students['Anna']}", {"note": "x"},
                expect=403)


def test_016_a2_one_download_has_the_familys_data_from_every_service(school):
    note(school, school.anna, "scales for Anna")
    parts = {
        service: school.world.client(service, "parent", school.parents["Anna"]).get("/my/data")
        for service in ("identity", "school", "billing", "messages")
    }
    assert parts["identity"]["accounts"][0]["email"] == "anna@example.test"
    assert parts["school"]["lessons"][0]["note"] == "scales for Anna"
    assert parts["billing"]["invoices"][0]["number"] == "2026-0001"
    assert "2026-0001" in parts["messages"]["messages"][0]["subject"]
    assert "ben@example.test" not in json.dumps(parts)


def leave(school, name, day, expect=None):
    return school.office.post(f"/families/{school.families[name]}/left", {"date": day},
                              expect=expect)


def test_016_a3_a4_deleted_after_one_year_invoices_stay_ten(school):
    assert leave(school, "Anna", "2027-01-31", expect=422)["detail"] == "has_active_places"
    school.office.post(f"/places/{school.anna['id']}/end", {"end_date": "2027-01-01"})
    leave(school, "Anna", "2027-01-31")
    school.world.at("2028-01-30T06:00")
    school.world.jobs()
    school.world.flush()
    assert school.office.get(f"/families/{school.families['Anna']}")
    assert any("anna@example.test" in m for m in school.world.mail())
    school.world.at("2028-01-31T06:00")
    school.world.jobs()
    school.world.flush()
    school.office.get(f"/families/{school.families['Anna']}", expect=404)
    assert school.world.mail("anna@example.test") == []
    for service in ("identity", "school", "billing", "messages"):
        with school.world.apps[service].state.sessions() as session:
            base = __import__(f"{service}.models", fromlist=["Base"]).Base
            for table in base.metadata.sorted_tables:
                rows = str(session.execute(table.select()).all())
                if table.name in ("invoices", "invoice_lines", "pay_backs"):
                    assert "anna@example.test" not in rows
                else:
                    assert "anna@example.test" not in rows and "Anna" not in rows, table.name
    [invoice] = school.invoices("Anna")
    assert invoice["customer"]["parents"][0]["name"] and "Anna X" in str(invoice["lines"])
    assert school.money.get(f"/invoices/{invoice['id']}/pdf").status_code == 200
    school.world.at("2036-12-31T06:00")
    school.world.jobs()
    assert school.invoices("Anna")
    school.world.at("2037-01-01T06:00")
    school.world.jobs()
    assert school.invoices("Anna") == []
