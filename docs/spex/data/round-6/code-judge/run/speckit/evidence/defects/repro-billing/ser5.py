"""Real pg_dump backup, repayment, restore of the dump, then the product's own restore step."""
import os, subprocess, sys
from h import *

client, db, shop = start()
family, (child,) = shop.family()
shop.enrol(family, child, shop.piano)
shop.run()
inv = shop.invoices(family)[0]
shop.statement(f"7800;CZK;{inv['variable_symbol']};A;x")  # paid in full
post(client, f"/invoices/{inv['id']}/credit-notes", {"amount": 1000, "reason": "r"})
print("before backup:"); credit(client, family)
name = db.engine.url.database
pg = ["docker", "exec", "-i", "cj-repro-billing-pg"]
dump = subprocess.run(pg + ["pg_dump", "-U", "postgres", name], check=True, capture_output=True).stdout
print("backup taken (pg_dump)")
post(client, f"/families/{family}/repayments", {"amount": 1000, "note": "cash"})
credit(client, family)
print("money-to-repay:", client.get("/money-to-repay", headers=OFFICE).json())
client.__exit__(None, None, None); db.engine.dispose()
psql = pg + ["psql", "-q", "-U", "postgres", "-v", "ON_ERROR_STOP=1"]
subprocess.run(psql + ["-d", "postgres", "-c", f'DROP DATABASE "{name}" WITH (FORCE)', "-c", f'CREATE DATABASE "{name}"'], check=True)
subprocess.run(psql + ["-d", name], input=dump, check=True, capture_output=True)
print("backup restored; now journal.apply (what `songthrush restore` runs)")
db2 = type(db)(db.engine.url.render_as_string(hide_password=False))
with db2.transaction() as session:
    print("journal.apply ->", journal.apply(session))
app = build(load_settings("billing"), db2, start_bus=False, public_key=testing.KEY.public_key())
with TestClient(app) as c2:
    credit(c2, family)
    print("money-to-repay:", c2.get("/money-to-repay", headers=OFFICE).json())
    post(c2, f"/families/{family}/repayments", {"amount": 1000, "note": "paid a second time"})
    credit(c2, family)
