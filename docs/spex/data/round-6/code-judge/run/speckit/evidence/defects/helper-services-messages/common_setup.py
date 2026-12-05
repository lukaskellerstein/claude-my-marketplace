import sys, uuid
from pathlib import Path
R = Path(__file__).resolve().parents[3]
SVC = R / "clean/services/messages"
sys.path.insert(0, str(SVC))
from sqlalchemy import select
from app.db.models import Message, shared
from app.events import families, lessons, privacy
from app.adapters.email import FileEmailSender
from app.adapters.sms import FileSmsSender
from app.domain.send import deliver_pending, writers, queue
from common import clock, testing
db = testing.fresh_database("messages", migrations=str(SVC / "migrations"))
def family(contacts):
    ident = str(uuid.uuid4())
    testing.deliver(db, shared, families.family_changed, "family_changed",
        {"family_id": ident, "language": "en",
         "contacts": [{"name": "P", "email": e, "phone": ""} for e in contacts]})
    return ident
def deliver(out):
    return deliver_pending(db, writers(FileEmailSender(str(out)), FileSmsSender(str(out))))
def files(out):
    return sorted(p.name for p in (Path(out) / "email").glob("*"))
def rows():
    with db.transaction() as s:
        return [(m.family_id and str(m.family_id), m.recipient, m.state, m.key) for m in s.scalars(select(Message))]
