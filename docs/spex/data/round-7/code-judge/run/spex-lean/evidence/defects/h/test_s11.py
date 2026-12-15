from summer_setup import Summer

def test_s11(world):
    s = Summer(world).open()
    b = s.hold("Anna")["booking_id"]
    world.flush()
    # no card was ever entered; unauthenticated visitor just sends "success"
    r = s.till.post(f"/public/summer/{b}/finish", {"answer": "success"})
    print("finish response:", r)
    world.flush()
    print("bookings:", [(x["id"]==b, x["status"], x["amount"]) for x in s.bookings()])
    assert r["status"] == "paid"
