"""SER-6: steps_of on one Bash tool call whose command is '/a' * n, timed at several n.

    python SER-6.py 200 2000 20000
A control with the same length but spaces between the parts ('/a ' * n) is timed too.
"""

import os
import sys
import time

UNIT = os.environ["UNIT"]
sys.path[:0] = [UNIT]

from flywheel_api.exchange import steps_of  # noqa: E402


def timed(command: str) -> tuple[float, str]:
    events = [{"type": "assistant", "tools": [{"name": "Bash", "id": "t", "input": {"command": command}}]}]
    start = time.perf_counter()
    steps = steps_of(events, "t1")
    return time.perf_counter() - start, steps[0]["input"]


previous = None
for n in map(int, sys.argv[1:]):
    seconds, shown = timed("/a" * n)
    control, _ = timed("/a " * n)
    growth = f"  ({seconds / previous[1]:.0f} times the time for {n / previous[0]:.0f} times the data)" if previous else ""
    print(
        f"n={n:>6}  input {2 * n:>6} bytes  steps_of {seconds:9.4f} s{growth}"
        f"   | with spaces, {3 * n} bytes: {control:.4f} s   | shown: {len(shown)} characters",
        flush=True,
    )
    previous = (n, seconds)

# Does the rest of the process run meanwhile? A second thread wakes every 10 ms and notes its longest pause.
import threading  # noqa: E402

gaps: list[float] = []
stop = threading.Event()


def beat() -> None:
    last = time.perf_counter()
    while not stop.is_set():
        time.sleep(0.01)
        now = time.perf_counter()
        gaps.append(now - last)
        last = now


thread = threading.Thread(target=beat)
thread.start()
time.sleep(0.5)
idle = max(gaps)
gaps.clear()
seconds, _ = timed("/a" * previous[0])
stop.set()
thread.join()
print(
    f"a second thread that wakes every 10 ms: longest pause {idle * 1000:.0f} ms while idle, "
    f"{max(gaps):.2f} s while steps_of ran for {seconds:.2f} s (n={previous[0]})"
)
