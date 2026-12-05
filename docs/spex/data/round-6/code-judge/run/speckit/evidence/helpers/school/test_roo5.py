"""The restore step of ops/backup/restore.sh for school: app.cli.restore against the backup copy."""
import os
from datetime import date, timedelta

from sqlalchemy import create_engine, text

from app.cli import restore
from app.events import freeze as freezing
from common import clock, testing
from common.config import local_database_server
from tests.school import School, monday


def test_roo5(client, db, monkeypatch, tmp_path):
    school = School(client, first=monday(1), weeks=12)
    student, family = school.student()
    parent = testing.headers("parent", family_id=family)
    school.post("/enrolments", **school.lesson_request(student))
    first = sorted(school.lessons(), key=lambda x: x["day"])[0]
    pid = first["students"][0]["participant_id"]
    print("\nexcuse", first["day"], client.post(f"/participants/{pid}/excuse", headers=parent).status_code)
    offer = client.post("/makeup-offers", headers=testing.headers("teacher", teacher_id=school.teacher),
                        json={"room_id": school.piano_room, "day": str(school.first + timedelta(days=1)),
                              "start": "10:00", "minutes": 45}).json()
    print("book make-up", client.post("/makeup-bookings", headers=parent,
          json={"participant_id": pid, "offer_id": offer["id"]}).status_code)

    # BACKUP: a full copy of the database before the month is closed
    source = db.engine.url.database
    copy = source + "_bk"
    db.engine.dispose()
    admin = create_engine(f"{local_database_server()}/postgres", isolation_level="AUTOCOMMIT")
    with admin.connect() as c:
        c.execute(text("SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE datname=:d"), {"d": source})
        c.execute(text(f'CREATE DATABASE "{copy}" TEMPLATE "{source}"'))
    print("backup taken (database copy)")

    # AFTER THE BACKUP: month over, lessons marked, month closed (journal written)
    real = clock.now
    monkeypatch.setattr(clock, "now", lambda: real() + timedelta(days=75))
    office = testing.headers("office")
    month = first["day"][:7]
    listing = client.get(f"/lessons?first={school.first}&last={school.first + timedelta(days=70)}",
                         headers=office).json()
    for lesson in listing:
        if lesson["day"][:7] == month and lesson["state"] == "planned":
            marks = [{"participant_id": s["participant_id"], "mark": "attended"}
                     for s in lesson["students"] if s.get("mark") is None]
            if marks:
                a = client.put(f"/lessons/{lesson['id']}/marks", json={"marks": marks}, headers=office)
                assert a.is_success, a.text
    os.makedirs(tmp_path / "school", exist_ok=True)
    from app.domain import journal
    monkeypatch.setattr(journal, "DIRECTORY", str(tmp_path / "school"))
    frozen = freezing.freezer(db)({"month": month})
    print("close month", month, "-> locked lessons:", len(frozen.get("lessons", [])), frozen.get("unmarked", ""))

    # RESTORE: the backup database, then the very step restore.sh runs
    monkeypatch.setenv("DATABASE_URL", f"{local_database_server()}/{copy}")
    monkeypatch.setenv("JOURNAL_DIR", str(tmp_path))
    print("python -m app.cli.restore (school) on the restored backup:")
    try:
        restore.main()
        print("OK")
    except Exception as error:
        print("FAILED:", type(error).__name__, str(error).split("[SQL")[0])
        raise SystemExit(1)
