from h import *
client, db, shop = start()
family, (child,) = shop.family()
enr = shop.enrol(family, child, shop.piano)
print("run 1:", shop.run())
inv = invoices(shop, family)[0]
post(client, f"/invoices/{inv['id']}/credit-notes", {"enrolment_id": enr, "amount": 500, "reason": "forgiven"})
invoices(shop, family)
print("run 2, same term:", shop.run())
invoices(shop, family)
