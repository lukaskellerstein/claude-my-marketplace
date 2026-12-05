import pathlib
R = pathlib.Path(__file__).parent
E = R.parent
SETUP = ("Setup: own throwaway PostgreSQL (docker run postgres:18-alpine on 127.0.0.1:56871), the billing app of clean/ in a TestClient,\n"
         "TEST_PG_PORT=56871 PYTHONPATH=repro-billing:clean/services/billing:clean/libs/common\n")
def keep(name):
    return "\n".join(l for l in (R / name).read_text().splitlines()
                     if " INFO " not in l and not l.startswith('{"'))
def write(ident, scripts, why):
    body = SETUP
    for s in scripts:
        body += f"\n$ python repro-billing/{s}.py\n{keep(s + '.out')}\n"
    (E / f"{ident}.txt").write_text(body + f"\nWhy: {why}\n")
write("SER-1", ["ser1"], "the 500 forgiven by credit note D2026-0001 is billed again as invoice 2026-0002 (adjustment 500).")
write("SER-2", ["ser2"], "an invoice nobody paid ends with 15600 of credit notes on 7800 and 7800 of family credit, which was then repaid.")
write("SER-3", ["ser3"], "the invoice is still unpaid (owed 2900), yet 2000 deposit is offered, counted as credit and accepted as repaid.")
write("SER-4", ["ser4", "ser4school"], "NOT SHOWN: a hand-delivered second event is dropped, but the school's job sends one makeup_expired per enrolment, after the term, with all lost lessons; no second event came.")
write("SER-5", ["ser5"], "after restore and journal.apply the repaid 1000 is back as credit, listed to repay, and a second repayment is accepted.")
write("SER-6", ["ser6"], "the same 1000 of credit is used on invoice 2026-0002 and repaid; balance -1000. (Plain simultaneous requests did not hit it in 10 tries; holding the invoice transaction open did.)")
write("SER-7", ["ser7"], "NOT SHOWN as slow: 100 times the data took 103 times the time (0.30 s to 30.93 s), under the 1000 times bar.")
write("SER-8", ["ser8"], "100 times the data (lessons and rates) took about 9600 times the time (0.007 s to 67.474 s).")
