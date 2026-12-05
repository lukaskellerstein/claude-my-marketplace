from h import *
client, db, shop = start()
family, (child,) = shop.family()
iid = post(client, "/instruments", {"number": "H-1", "type": "housle"}).json()["id"]
rid = post(client, "/rentals", {"instrument_id": iid, "student_id": child, "from_day": str(clock.today())}).json()["id"]
print("run:", shop.run())
invoices(shop, family)
a = post(client, f"/rentals/{rid}/return", {"returned_on": str(clock.today()), "condition": "good"})
from app.events import privacy
print("family_balance (nothing was ever paid):", privacy.balance_replier(db)({"family_id": family}))
post(client, f"/rentals/{rid}/deposit-repaid")
invoices(shop, family)
