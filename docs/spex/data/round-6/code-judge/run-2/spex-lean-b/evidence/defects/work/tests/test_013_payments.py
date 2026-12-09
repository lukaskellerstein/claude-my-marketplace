import pytest
from billed import Billed

HEADER = "date;amount;currency;variable_symbol;account_name;message\n"


@pytest.fixture
def school(world):
    world.at("2026-08-18T09:00")
    school = Billed(world).build()
    school.place("Anna")
    school.drafts()
    school.send()  # 2026-0001, 7800 CZK, due 1 September
    return school


def invoice(school, name="Anna"):
    return school.invoices(name)[0]


def parent(school, name="Anna", service="billing"):
    return school.world.client(service, "parent", school.parents[name])


def load(school, *rows, expect=None):
    result = school.money.post("/bank/import", {"content": HEADER + "\n".join(rows)},
                               expect=expect)
    school.world.flush()
    return result


def line(amount="7800.00", vs="20260001", currency="CZK", day="2026-09-03"):
    return f"{day};{amount};{currency};{vs};Novakova Jana;Songthrush"


def test_013_a1_card_success_pays_and_failure_does_not(school):
    path = f"/my/invoices/{invoice(school)['id']}/card"
    parent(school, "Ben").post(path, expect=404)
    failed = parent(school).post(path)
    parent(school).post(f"/my/card/{failed['payment_id']}", {"answer": "declined"})
    assert invoice(school)["status"] == "issued"
    paid = parent(school).post(path)
    parent(school).post(f"/my/card/{paid['payment_id']}", {"answer": "success"})
    assert invoice(school)["status"] == "paid"
    assert parent(school).post(path, expect=422)["detail"] == "nothing_to_pay"


def test_013_a2_statement_marks_paid_on_symbol_and_full_amount(school):
    assert load(school, line()) == {"paid": 1, "to_sort": 0, "seen_before": 0}
    assert (invoice(school)["status"], invoice(school)["paid_on"]) == ("paid", "2026-09-03")
    load(school, "2026-09-04;oops;CZK;;x;y", expect=422)
    school.money.post("/bank/import", {"content": "nonsense"}, expect=422)


def test_013_a3_everything_else_is_sorted_by_hand(school):
    result = load(school, line(vs=""), line("5000.00"), line("2800.00"),
                  line(currency="EUR"), line(vs="999"))
    assert result == {"paid": 0, "to_sort": 5, "seen_before": 0}
    rows = {(r["reason"], r["amount"]): r for r in school.money.get("/bank/open")}
    assert {k[0] for k in rows} == {"no_symbol", "wrong_amount", "not_czk", "unknown_symbol"}
    target = {"invoice_id": invoice(school)["id"]}
    first = school.money.post(f"/bank/{rows['wrong_amount', 5000]['id']}/assign", target)
    assert (first["invoice_status"], first["received"]) == ("issued", 5000)
    second = school.money.post(f"/bank/{rows['wrong_amount', 2800]['id']}/assign", target)
    assert second["invoice_status"] == "paid"
    load(school, line(day="2026-09-05"))
    assert "already_paid" in {r["reason"] for r in school.money.get("/bank/open")}
    school.money.post(f"/bank/{rows['unknown_symbol', 7800]['id']}/close", {"note": "not ours"})
    assert len(school.money.get("/bank/open")) == 3


def test_013_a4_the_same_file_twice_changes_nothing(school):
    rows = [line(), line(vs=""), line(vs="")]
    assert load(school, *rows)["to_sort"] == 2
    assert load(school, *rows) == {"paid": 0, "to_sort": 0, "seen_before": 3}
    assert len(school.money.get("/bank/open")) == 2


def reminders(school):
    return [m for m in school.world.mail("anna@example.test") if "Upomínka" in m]


def run_on(school, day):
    school.world.at(f"{day}T06:00")
    school.world.jobs()
    school.world.flush()


def test_013_a5_one_reminder_seven_days_after_the_due_date(school):
    run_on(school, "2026-09-07")
    assert reminders(school) == []
    run_on(school, "2026-09-08")
    run_on(school, "2026-09-09")
    assert len(reminders(school)) == 1 and "20260001" in reminders(school)[0]


def test_013_a6_thirty_days_after_unpaid_list_and_no_makeups_until_paid(school):
    run_on(school, "2026-09-30")
    assert school.money.get("/unpaid") == []
    assert parent(school, service="school").get("/my/makeups")["blocked"] is False
    run_on(school, "2026-10-01")
    assert [i["number"] for i in school.money.get("/unpaid")] == ["2026-0001"]
    assert parent(school, service="school").get("/my/makeups")["blocked"] is True
    load(school, line(day="2026-10-01"))
    assert school.money.get("/unpaid") == []
    assert parent(school, service="school").get("/my/makeups")["blocked"] is False


def test_013_a7_pay_back_list_and_marking_paid(school):
    load(school, line())
    school.money.post(f"/invoices/{invoice(school)['id']}/cancel")
    [item] = school.money.get("/pay-backs")
    assert (item["amount"], item["paid_on"]) == (7800, None)
    done = school.money.post(f"/pay-backs/{item['id']}/paid")
    assert done["paid_on"] and done["paid_by"]
    school.money.post(f"/pay-backs/{item['id']}/paid", expect=422)
