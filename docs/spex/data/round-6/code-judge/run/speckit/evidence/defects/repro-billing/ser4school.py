import sys, tempfile
from datetime import timedelta
from fastapi.testclient import TestClient
from app.db import makeup
from app.db.models import shared
from app.domain import journal
from app.main import build
from common import clock, testing
from common.config import load_settings
from tests.school import OFFICE, School

db = testing.fresh_database("school", migrations="/Users/lukaskellerstein/Projects/Github/lukaskellerstein/claude-my-marketplace/docs/spex/data/round-6/code-judge/run/speckit/clean/services/school/migrations")
journal.DIRECTORY = tempfile.mkdtemp()
app = build(load_settings("school"), db, start_bus=False, public_key=testing.KEY.public_key())
with TestClient(app) as client:
    school = School(client)
    student, _ = school.student()
    school.post("/enrolments", **school.lesson_request(student))
    lessons = sorted(school.lessons(), key=lambda x: x["day"])
    real = clock.now
    def run(label):
        with db.transaction() as s:
            n = makeup.report_expired(s)
        ev = testing.published(db, shared, "makeup_expired")
        print(f"{label}: report_expired -> {n}; makeup_expired events so far: {[len(e['lesson_ids']) for e in ev]} lessons each")
    school.post("/lessons/cancel", lesson_ids=[lessons[0]["id"]], confirm=True)
    run("first lesson cancelled, term running")
    school.post("/lessons/cancel", lesson_ids=[lessons[3]["id"]], confirm=True)
    run("second lesson (3 weeks later) cancelled, term running")
    clock.now = lambda: real() + timedelta(weeks=20)
    OFFICE = testing.headers("office")
    for l in school.lessons(OFFICE):
        if l["state"] == "planned":
            marks = [{"participant_id": s["participant_id"], "mark": "attended"} for s in l["students"]]
            client.put(f"/lessons/{l['id']}/marks", json={"marks": marks}, headers=OFFICE)
    run("term over, all marked")
    run("job runs again")
