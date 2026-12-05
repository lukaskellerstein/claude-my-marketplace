import sys, tempfile, time, resource
from common_setup import *
N = int(sys.argv[1])
out = tempfile.mkdtemp(); d = Path(out) / "email"; d.mkdir()
for i in range(N):
    (d / f"2026-01-01_old-{i}.eml").write_bytes(b"x" * 600)
with db.transaction() as s:
    for i in range(N):
        queue(s, key=f"ann-1-p{i}@example.test", channel="email", topic="announcement", language="en",
              recipient=f"p{i}@example.test", subject="s", body="b")
t = time.perf_counter(); c = time.process_time(); total = 0
while True:
    n = deliver(out)
    if not n: break
    total += n
    if time.perf_counter() - t > 480:
        print("stopped early"); break
el = time.perf_counter() - t
print(f"N={N}: existing files={N}, delivered {total} messages in {el:.3f} s (cpu {time.process_time()-c:.3f} s)")
import shutil; shutil.rmtree(out)
