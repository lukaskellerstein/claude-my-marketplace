import sys
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from st_common import db as stdb
from st_common.errors import AppError
from billing_app.models import *
from billing_app import payments, pay
eng = create_engine(sys.argv[1]); Base.metadata.drop_all(eng); Base.metadata.create_all(eng)
stdb._factory = sessionmaker(eng, expire_on_commit=False); stdb._bases[0] = Base
if sys.argv[2] == "S1-5":
    msg = "x" * 700
    f = ("date;amount;currency;variable_symbol;account_name;message\n"
         "2026-09-03;100.00;CZK;;Jana;short message\n"
         f"2026-09-04;200.00;CZK;;Petr;{msg}\n").encode()
    s = stdb.session()
    try:
        print(payments.import_statement(s, f)); s.commit()
    except Exception as e:
        print("ERROR", type(e).__name__, str(e).splitlines()[0]); s.rollback()
    print("payments stored:", s.query(Payment).count())
else:
    s = stdb.session()
    for m in ("2026-05", "2026-5"):
        try:
            pay.close(s, m, "office"); s.commit(); print("closed", m)
        except AppError as e:
            print("refused", m, e); s.rollback()
    print("MonthClose keys:", [x.month for x in s.query(MonthClose)])
    print("view 2026-05 closed?", pay.month_view(s, "2026-05")["closed"], "| view 2026-5 closed?", pay.month_view(s, "2026-5")["closed"])
