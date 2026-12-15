import time,sys
class Inv: pass
def run(n):
    invs={f"k{i}":Inv() for i in range(n)}
    t=time.perf_counter()
    for r in range(n):  # rows == invoices
        invoice=invs[f"k{r}"]
        due={k:1 for k,i in invs.items() if i is invoice}   # statements.py:62 loop shape
    return time.perf_counter()-t
a=run(100); b=run(10000)
print(f"100 rows x 100 invoices: {a:.5f}s\n10000 rows x 10000 invoices: {b:.3f}s\nratio (100x data): {b/a:.0f}x")
