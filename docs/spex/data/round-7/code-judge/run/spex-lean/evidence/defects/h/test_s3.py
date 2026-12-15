from summer_setup import Summer

def test_s3(world):
    s = Summer(world).open()
    a = s.hold("Anna")["booking_id"]            # 10:00
    world.flush()
    world.at("2027-05-03T10:10")
    s.pay(a, flush=False)                        # card paid in time, event not yet delivered
    world.at("2027-05-03T10:16")                 # hold of a is over
    b = s.hold("Anna")["booking_id"]            # same child, new hold
    s.pay(b)                                     # flush delivers summer.paid for both
    rows = s.bookings()
    print([(x["id"] == a, x["id"] == b, x["first_name"] if "first_name" in x else x.get("child"), x["status"], x["amount"]) for x in rows])
    assert len(rows) == 2
