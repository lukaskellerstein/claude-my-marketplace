import json,sys
from errs import AppError
# the exact raise statements of joining._open (status "closed") and billing.rent (status "rented")
for code,kw in [("application_not_open",dict(state="closed")),("instrument_not_available",dict(state="rented"))]:
    try: raise AppError(code, **kw)
    except AppError as e: print(json.dumps({"detail":e.detail}))
