from sqlalchemy import select
from songthrush.common import clock
from songthrush.school import retention
from songthrush.school.models import Family, Student, Application
from datetime import date

def test_declined_family_deleted(world):
    app = world.app("school")
    with world.db("school") as db:
        f = Family(account_id="a1", email="x@e.com", name="X", phone="1", language="cs")
        db.add(f); db.flush()
        s = Student(family_id=f.id, name="Kid", birth_date=date(2015,1,1), photo=False)
        db.add(s); db.flush()
        db.add(Application(student_id=s.id, days=[0], times="", plays="", created_at=clock.now(), status="declined"))
    with world.db("school") as db:
        print("families before:", db.scalars(select(Family.id)).all())
        retention.purge(db)
    with world.db("school") as db:
        print("families after purge:", db.scalars(select(Family.id)).all())
        print("students after:", db.scalars(select(Student.id)).all())
        assert db.scalars(select(Family.id)).all(), "family deleted the same day its application was declined"
