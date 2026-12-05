import time
from datetime import date
from app.domain.pay import pay, Taught, Rate

def data(teachers, lessons):
    rates = [Rate(t, k, 500, d) for t in range(teachers) for k in ("individual", "group")
             for d in (date(2020,1,1), date(2025,1,1))]
    ls = [Taught(i % teachers, "individual" if i % 2 else "group", 45, date(2026,3,1)) for i in range(lessons)]
    return ls, rates

for teachers, lessons in ((20, 4000), (2000, 400000)):
    ls, rates = data(teachers, lessons)
    t = time.perf_counter()
    lines, missing = pay(ls, rates)
    print(f"lessons={len(ls)} rates={len(rates)} lines={len(lines)} missing={len(missing)} time={time.perf_counter()-t:.3f}s", flush=True)
