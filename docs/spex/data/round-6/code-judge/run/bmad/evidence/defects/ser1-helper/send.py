import logging, uuid, glob
from datetime import timedelta
from email.headerregistry import Address
from sqlalchemy import select, update
from app import delivery
from app.config import Settings
from app.email import make_sender
from app.jobs import jobs
from app.models import Message
from app.sms import make_sms_sender
from songthrush_common import clock
from songthrush_common.consumer import retry_delay
from songthrush_common.db import Database
from songthrush_common.migrations import run_migrations
from songthrush_common.scheduler import run_job

s = Settings()
run_migrations(s.database_url, "migrations")
db = Database(s.database_url)
addresses = ["jan..novak@example.com", "jan.@example.com", "jiří@example.com", "jan.novak@example.com"]
for a in addresses:
    try:
        Address("Jan", addr_spec=a); print(f"Address(addr_spec={a!r}) ok")
    except Exception as e:
        print(f"Address(addr_spec={a!r}) raises {type(e).__name__}: {e}")
with db.session() as session:
    for a in addresses:
        delivery.queue(session, source_id=uuid.uuid4(), channel="email", kind="invoice", family_id=uuid.uuid4(),
                       to_name="Jan Novak", to_address=a, subject="Invoice", body="body\n", created_at=clock.now())
job = jobs(make_sender(s), make_sms_sender(s))[0]
logging.basicConfig(level=logging.WARNING, format="%(message)s")
log = logging.getLogger("songthrush.delivery")
def sess():
    return db.session()
for run in range(1, 101):
    if run == 4: log.setLevel(logging.CRITICAL)
    if run == 100: log.setLevel(logging.WARNING)
    with sess() as session:   # fast-forward the back-off wait
        session.execute(update(Message).where(Message.status == "queued").values(next_attempt_at=clock.now() - timedelta(seconds=1)))
    run_job(db, job)
with sess() as session:
    for m in session.scalars(select(Message).order_by(Message.to_address)):
        print(f"{m.to_address!r}: status={m.status} attempts={m.attempts} sent_at={m.sent_at}")
print("retry_delay for attempts 7, 100, 100000:", retry_delay(7), retry_delay(100), retry_delay(100000))
files = glob.glob(s.outbox_dir + "/email/*.eml")
print("email files written:", len(files))
for f in files:
    print([l for l in open(f, encoding="utf-8").read().splitlines() if l.startswith("To:")])
