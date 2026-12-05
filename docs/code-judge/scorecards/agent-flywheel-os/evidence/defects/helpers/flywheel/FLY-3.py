"""FLY-3: a failed evaluation leaves the brain's MLflow run RUNNING."""

import os
import signal
import tempfile
import time
from pathlib import Path

import fly_common
import conftest
from flywheel_loop import FlywheelError
from flywheel_loop import __main__ as entry

print("== A. the project's own test case: api.fail_split = 'validation', then training.run()")
training, api, mlflow = fly_common.make_training("opencode-is-not-reached")
api.fail_split = "validation"
try:
    training.run()
except FlywheelError as exc:
    print(f"training.run() raised FlywheelError: {exc}")
fly_common.show_runs(mlflow)
child = mlflow.by_name("tr-1 v0")
print(f"RESULT A: parent status {mlflow.by_name('training tr-1')['status']}, child 'tr-1 v0' status {child['status']}\n")


class TermWhileWaiting(conftest.FakeAPI):
    """The project's FakeAPI; the process gets SIGTERM while wait polls brain v1's evaluation."""

    def wait(self, usecase, job_id, poll_s, timeout_s):
        if job_id == "job3":
            print("(wait is polling job3, the train evaluation of brain v1: SIGTERM arrives now)", flush=True)
            os.kill(os.getpid(), signal.SIGTERM)
            time.sleep(5)  # the poll's sleep; the handler ends it
        return super().wait(usecase, job_id, poll_s, timeout_s)


print("== B. SIGTERM (a deleted Job's pod) while wait polls, with the handler of flywheel_loop.__main__")
signal.signal(signal.SIGTERM, entry._stop)  # what main() installs
with tempfile.TemporaryDirectory(prefix="fly3-") as tmp:
    script = fly_common.fake_opencode(
        Path(tmp), {"files": {"AGENTS.md": "Cite the articles. score: 0.8"}, "change": fly_common.change("no citations", "AGENTS.md: cite")}
    )
    training, api, mlflow = fly_common.make_training(script, api_cls=TermWhileWaiting, iterations=1)
    try:
        training.run()
    except SystemExit as exc:
        print(f"training.run() ended with SystemExit({exc.code})")
fly_common.show_runs(mlflow)
print(f"RESULT B: parent status {mlflow.by_name('training tr-1')['status']}, child 'tr-1 v1' status {mlflow.by_name('tr-1 v1')['status']}")
