import uuid
from tests.conftest import *  # noqa
from tests.shop import Shop
from app.db.models import *  # noqa
from app.db.models import TermCopy
from app.domain import accounts, corrections, invoicing


def test_s21(client, db):
    shop = Shop(client, db)
    family, (child,) = shop.family()
    shop.enrol(family, child, shop.piano)
    fam = uuid.UUID(family)
    with db.transaction() as s:
        accounts.credit(s, fam, 500, "seed", "start", "seed:1")
    with db.transaction() as s:
        print("\ncredit balance before:", accounts.balance(s, fam))
    # Office session A: repay 500 (holds only the "credit_note" counter lock), not yet committed.
    ta = db.transaction(); a = ta.__enter__()
    corrections.repay(a, fam, 500, "pay back", "office")
    a.flush()
    print("A: repay(500) done, uncommitted")
    # Invoice run B at the same moment: takes the "invoice" lock, does NOT wait for A.
    tb = db.transaction(); b = tb.__enter__()
    term = b.get(TermCopy, uuid.UUID(shop.term))
    inv = invoicing.issue(b, term, fam, "office")
    b.flush()
    print("B: invoice issued without waiting for A:", inv.number, "total", inv.total,
          "lines", [(l["kind"], l["amount"]) for l in inv.snapshot["lines"]])
    tb.__exit__(None, None, None)
    ta.__exit__(None, None, None)
    with db.transaction() as s:
        print("credit balance after both committed:", accounts.balance(s, fam))
