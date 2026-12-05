from h import *
from app.events import money_back
client, db, shop = start()
family, (child,) = shop.family()
enr = shop.enrol(family, child, shop.piano)
shop.run()
for lesson in (str(uuid.uuid4()), str(uuid.uuid4())):
    shop.deliver(money_back.makeup_expired, "makeup_expired", term_id=shop.term, enrolment_id=enr, family_id=family, lesson_ids=[lesson])
    print("delivered makeup_expired (new event id) lesson_ids=[", lesson, "]")
    credit(client, family)
