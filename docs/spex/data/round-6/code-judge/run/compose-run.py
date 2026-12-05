"""The start command of a round 6 result: `docker compose up`, stopped cleanly.

Code Judge stops a product by killing its whole process group: SIGTERM, then SIGKILL 0.5 s later.
That is too soon for `docker compose up` to stop its containers, so the stack stayed up and held
the port, and the judge's next start found the port busy. Here `up` runs in a session of its own,
and on SIGTERM a `docker compose down` (volumes kept) starts in another session, so the kill of
this group cannot cut it short. COMPOSE_PROJECT_NAME and the port come from the environment.
"""
import signal
import subprocess
import sys

up = subprocess.Popen(["docker", "compose", "up"], start_new_session=True)


def stop(*_):
    subprocess.Popen(["docker", "compose", "down", "--timeout", "5"], start_new_session=True,
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    sys.exit(0)


signal.signal(signal.SIGTERM, stop)
signal.signal(signal.SIGINT, stop)
sys.exit(up.wait())
