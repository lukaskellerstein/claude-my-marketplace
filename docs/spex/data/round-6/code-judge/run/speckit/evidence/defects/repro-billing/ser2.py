from h import *
client, db, shop = start()
family, (child,) = shop.family()
enr = shop.enrol(family, child, shop.piano)
print("run:", shop.run())
shop.enrol(family, child, shop.piano, enrolment_id=enr, state="ended", any_lesson_taken=False)
print("enrolment_changed: state=ended, any_lesson_taken=False (left before first lesson); invoice unpaid")
inv = invoices(shop, family)[0]
post(client, f"/invoices/{inv['id']}/credit-notes", {"amount": 7800, "reason": "left"})
invoices(shop, family); credit(client, family)
post(client, f"/invoices/{inv['id']}/credit-notes", {"enrolment_id": enr, "reason": "left"})
invoices(shop, family); credit(client, family)
post(client, f"/families/{family}/repayments", {"amount": 7800, "note": "cash"})
credit(client, family)
