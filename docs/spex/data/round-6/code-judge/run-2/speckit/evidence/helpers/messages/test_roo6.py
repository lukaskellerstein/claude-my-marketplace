import shutil
import time

from app.adapters.email import FileEmailSender


def run(root, existing, new):
    sender = FileEmailSender(str(root))
    sender.directory.mkdir(parents=True)
    for i in range(existing):
        (sender.directory / f"2026-01-01_old-{i}.eml").write_bytes(b"x" * 600)
    start = time.perf_counter()
    for i in range(new):
        sender.send(f"new-{i}", "a@example.test", "Subject", "text " * 50)
    took = time.perf_counter() - start
    shutil.rmtree(root)
    return took


def test_roo6(tmp_path):
    for _ in range(2):
        small = run(tmp_path / "s", 200, 20)
        large = run(tmp_path / "l", 20000, 2000)
        print(f"\nsmall: 200 files in outbox, 20 messages:      {small:.4f} s")
        print(f"large: 20000 files in outbox, 2000 messages:  {large:.2f} s")
        print(f"100x the data costs {large / small:.0f}x the time")
