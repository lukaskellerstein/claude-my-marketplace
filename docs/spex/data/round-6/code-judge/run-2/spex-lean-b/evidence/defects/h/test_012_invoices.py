import io
import threading

import pytest
from billed import Billed
from pypdf import PdfReader

from billing import invoicing


@pytest.fixture
def school(world):
    world.at("2026-08-18T09:00")
    return Billed(world).build()


def test_012_a1_one_term_invoice_two_weeks_before_with_no_vat(school):
    school.place("Anna")
    school.world.at("2026-08-17T09:00")
    school.world.jobs()
    assert school.invoices() == []  # fifteen days before
    school.world.at("2026-08-18T09:00")
    school.world.jobs()
    school.world.jobs()
    assert [i["status"] for i in school.invoices()] == ["draft"]
    school.send()
    school.drafts()
    school.send()
    [invoice] = school.invoices()
    assert (invoice["number"], invoice["issued_on"], invoice["due_on"]) == (
        "2026-0001", "2026-08-18", "2026-09-01")
    assert invoice["total"] == 7800 and "vat" not in str(invoice).lower()


@pytest.mark.parametrize("amount,discount", [(7800, 780), (5400, 540), (2901, 291), (0, 0)])
def test_012_a2_the_discounted_price_rounds_down(amount, discount):
    assert invoicing.discount_of(amount) == discount


def test_012_a2_highest_child_pays_full_two_and_three_children(school):
    school.siblings()
    school.place("Ema", minutes=30)
    school.place("Filip", minutes=60, start="15:00")
    school.drafts()
    [invoice] = school.invoices("Trio")
    assert invoice["total"] == 10200 + 5400 - 540
    school.place("Gita", start="17:00")
    one = school.world.client("billing", "office")
    one.post("/rentals", {
        "instrument_id": one.post("/instruments", {"number": "V1", "kind": "violin"})["id"],
        "student_id": school.students["Ema"], "term_id": school.term()["id"]})
    school.drafts()
    [invoice] = school.invoices("Trio")
    assert invoice["total"] == 10200 + (5400 - 540) + (7800 - 780) + 900 + 2000
    assert [a for k, a in school.amounts(invoice) if k in ("rent", "deposit")] == [900, 2000]


def test_012_a3_late_start_and_money_back_values(school):
    assert invoicing.course_amount(7800, 20, 20) == 7800
    assert invoicing.course_amount(5400, 7, 19) == 1989  # 1989.47 rounded down
    assert invoicing.lesson_value(5400, 19) == 284
    place = school.place("Anna", start_date="2027-01-04")
    school.drafts()
    left = len(school.lessons(place))
    full = len(school.lessons(school.place("Ben", start="16:00")))
    school.drafts()
    totals = {i["family_id"]: i["total"] for i in school.invoices()}
    assert totals[school.families["Anna"]] == 7800 * left // full


def missed_lesson(school):
    """Anna has one lesson in term 1 that is cancelled and never made up."""
    place = school.place("Anna", term=1)
    school.world.at("2026-09-14T08:00")
    lesson = school.lessons(place)[1]
    school.office.post(f"/lessons/{lesson['id']}/cancel", {"by": "teacher"})
    school.world.at("2027-02-01T06:00")
    school.world.jobs()
    return len(school.lessons(place))


def test_012_a4_money_back_is_a_line_on_the_next_invoice(school):
    count = missed_lesson(school)
    school.place("Anna", term=2, start_date="2027-02-01", start="16:00")
    school.drafts(2)
    [invoice] = [i for i in school.invoices("Anna") if i["term_id"] == school.term(2)["id"]]
    assert school.amounts(invoice) == [("course", 7800), ("credit", -(7800 // count))]
    school.drafts(2)  # made again, the money back is still used once
    assert school.invoices("Anna")[-1]["total"] == 7800 - 7800 // count


def test_012_a4_a_rest_or_no_next_invoice_goes_to_the_pay_back_list(school):
    from sqlalchemy import select

    from billing.models import PayBack

    school.place("Ben", start="16:00")
    school.money.post("/credits", {"family_id": school.families["Ben"], "amount": 9000,
                                   "reason": "big"})
    school.money.post("/credits", {"family_id": school.families["Cyril"], "amount": 100,
                                   "reason": "no invoice"})
    school.drafts()
    school.send()
    [invoice] = school.invoices("Ben")
    assert invoice["total"] == 0 and invoice["status"] == "paid"
    assert ("remainder", 1200) in school.amounts(invoice)
    with school.world.apps["billing"].state.sessions() as session:
        assert sorted(b.amount for b in session.scalars(select(PayBack))) == [100, 1200]


def test_012_a5_numbers_have_no_gaps_also_after_a_failure_and_at_once(school, monkeypatch):
    for index, name in enumerate(["Anna", "Ben", "Cyril"]):
        school.place(name, start=f"{14 + index}:00")
    school.drafts()
    ids = [i["id"] for i in school.invoices()]
    sessions = school.world.apps["billing"].state.sessions

    def broken(*args, **kwargs):
        raise RuntimeError("the disk is full")

    with monkeypatch.context() as patch:
        patch.setattr(invoicing, "email_family", broken)
        with pytest.raises(RuntimeError), sessions.begin() as session:
            invoicing.issue(session, ids[0])
    results = []

    def one(invoice_id):
        with sessions.begin() as session:
            item = invoicing.issue(session, invoice_id)
            results.append(item.number if item else None)

    threads = [threading.Thread(target=one, args=(i,)) for i in ids + ids]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert sorted(r for r in results if r) == ["2026-0001", "2026-0002", "2026-0003"]
    school.world.at("2027-01-18T09:00")
    school.place("Dan", term=2, start_date="2027-02-01")
    school.drafts(2)
    school.send(2)
    assert school.invoices()[-1]["number"] == "2027-0001"


def test_012_a6_a7_office_sends_and_parents_get_the_pdf_whatever_they_chose(school):
    school.place("Anna")
    school.world.flush()
    parent_messages = school.world.client("messages", "parent", school.parents["Anna"])
    parent_messages.put("/my/choices", {"broadcast": False, "offer": False})
    school.drafts()
    assert school.world.mail() == []  # a draft is not sent
    school.send()
    [mail] = school.world.mail("Anna@example.test".lower())
    assert "Faktura 2026-0001" in mail and "20260001" in mail
    [invoice] = school.invoices()
    parent = school.world.client("billing", "parent", school.parents["Anna"])
    assert parent.get("/my/invoices")[0]["number"] == "2026-0001"
    for lang, word in [("cs", "Variabilní symbol"), ("en", "Variable symbol")]:
        response = parent.get(f"/my/invoices/{invoice['id']}/pdf?lang={lang}")
        text = PdfReader(io.BytesIO(response.content)).pages[0].extract_text()
        assert word in text and "20260001" in text and "7 800 CZK" in text and "Anna X" in text
        assert "DPH" not in text and "VAT" not in text
    other = school.world.client("billing", "parent", school.parents["Ben"])
    other.get(f"/my/invoices/{invoice['id']}/pdf", expect=404)


def test_012_a8_extra_invoice_and_correction(school):
    school.place("Anna")
    school.drafts()
    school.send()
    school.place("Anna", teacher="t2", room="piano", weekday=2, start="16:00")
    school.world.flush()
    first, extra = school.invoices("Anna")
    assert (extra["kind"], extra["number"], extra["status"]) == ("extra", "2026-0002", "issued")
    assert extra["total"] == 7800
    cancelled = school.money.post(f"/invoices/{first['id']}/cancel")
    assert (cancelled["status"], cancelled["correction_number"]) == ("cancelled", "S2026-0001")
    school.money.post(f"/invoices/{first['id']}/cancel", expect=422)
    school.drafts()
    school.send()
    again = school.invoices("Anna")
    assert [i["number"] for i in again] == ["2026-0001", "2026-0002", "2026-0003"]
    assert again[-1]["kind"] == "term" and again[-1]["total"] == 7800


def test_012_a9_manual_money_back_needs_a_reason(school):
    family = school.families["Anna"]
    school.money.post("/credits", {"family_id": family, "amount": 500, "reason": ""}, expect=422)
    school.money.post("/credits", {"family_id": family, "amount": 500, "reason": "stopped"})
    school.place("Anna")
    school.drafts()
    [invoice] = school.invoices("Anna")
    assert invoice["total"] == 7300 and "stopped" in invoice["lines"][-1]["text_cs"]
