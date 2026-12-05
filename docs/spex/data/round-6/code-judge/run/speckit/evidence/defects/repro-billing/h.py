"""Shared set-up: a fresh throwaway database, the billing app, no change to the tree."""
import tempfile, uuid
from datetime import timedelta
from fastapi.testclient import TestClient
from app.db.models import shared
from app.domain import journal
from app.events import copies
from app.main import build
from common import clock, testing
from common.config import load_settings
from tests.shop import Shop

TREE = "/Users/lukaskellerstein/Projects/Github/lukaskellerstein/claude-my-marketplace/docs/spex/data/round-6/code-judge/run/speckit/clean/services/billing"
OFFICE = testing.headers("office")

def start():
    db = testing.fresh_database("billing", migrations=f"{TREE}/migrations")
    journal.DIRECTORY = tempfile.mkdtemp(prefix="cj-journal-")
    app = build(load_settings("billing"), db, start_bus=False, public_key=testing.KEY.public_key())
    client = TestClient(app)
    client.__enter__()
    return client, db, Shop(client, db)

def post(client, url, body=None):
    a = client.post(url, json=body, headers=OFFICE)
    print(f"POST {url} {body or ''} -> {a.status_code} {a.text}")
    return a

def invoices(shop, family):
    for i in shop.invoices(family):
        print(f"  invoice {i['number']} total={i['total']} owed={i['owed']} state={i['state']} lines="
              f"{[(x['kind'], x['amount']) for x in i['lines']]} notes={[(n['number'], n['amount']) for n in i['credit_notes']]}")
    return shop.invoices(family)

def credit(client, family):
    d = client.get(f"/families/{family}/credit", headers=OFFICE).json()
    print(f"  credit balance={d['balance']} entries={[(e['amount'], e['reason']) for e in d['entries']]}")
    return d["balance"]
