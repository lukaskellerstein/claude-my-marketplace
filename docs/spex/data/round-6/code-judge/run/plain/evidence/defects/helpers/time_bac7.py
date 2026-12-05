"""BAC-7: time the real email sender / forget with N message files already kept and M messages."""
import os
import shutil
import time
import uuid
from pathlib import Path

from messages_app import channels

root = Path(__file__).parent / "outbox-tmp"


def run(kept: int, sends: int) -> None:
    shutil.rmtree(root, ignore_errors=True)
    os.environ["OUTBOX_DIR"] = str(root)
    (root / "email").mkdir(parents=True)
    for _ in range(kept):
        (root / "email" / f"20260101T000000000000_{uuid.uuid4()}.eml").write_text("old")
    keys = [str(uuid.uuid4()) for _ in range(sends)]
    t = time.perf_counter()
    for k in keys:
        channels.email_sender.send(k, "a@example.com", "News", "Hello")
    sent = time.perf_counter() - t
    t = time.perf_counter()
    for k in keys:
        channels.email_sender.forget(k)
    forgot = time.perf_counter() - t
    print(f"kept={kept:6d} messages={sends:5d}  send: {sent:9.4f} s ({sent / sends * 1000:.3f} ms each)  "
          f"forget: {forgot:9.4f} s ({forgot / sends * 1000:.3f} ms each)", flush=True)
    shutil.rmtree(root)
    return sent, forgot


run(100, 10)  # warm up
a = run(100, 10)
b = run(10000, 1000)
print(f"100 times the data: send time x{b[0] / a[0]:.0f}, forget time x{b[1] / a[1]:.0f}")
