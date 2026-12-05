from common import testing
from tests.shop import Shop


def test_roo1(client, db):
    shop = Shop(client, db)
    family, (child,) = shop.family()
    enrolment = shop.enrol(family, child, shop.piano)
    office = testing.headers("office")
    print("\nrun 1:", shop.run())
    (inv,) = shop.invoices(family)
    print("invoice", inv["number"], "total", inv["total"], "owed", inv["owed"])
    answer = client.post(f"/invoices/{inv['id']}/credit-notes", headers=office,
                         json={"amount": 500, "enrolment_id": enrolment, "reason": "goodwill"})
    print("POST credit-note amount=500 ->", answer.status_code, answer.json())
    print("owed after note:", shop.invoices(family)[0]["owed"])
    preview = client.post("/invoice-runs/preview", headers=office, json={"term_id": shop.term}).json()
    print("preview:", [(l["kind"], l["amount"]) for i in preview["invoices"] for l in i["lines"]])
    print("run 2 (same term):", shop.run())
    for i in shop.invoices(family):
        print("invoice", i["number"], "total", i["total"], "owed", i["owed"],
              [(l["kind"], l["amount"]) for l in i["lines"]])
    print("sum owed:", sum(float(i["owed"]) for i in shop.invoices(family)))
