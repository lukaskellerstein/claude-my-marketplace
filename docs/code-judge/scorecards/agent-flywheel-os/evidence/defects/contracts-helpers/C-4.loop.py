"""C-4, the loop's half: the API answers the second read of brain v0's
train evaluation (job1) with state completed and "tasks": null (C-4.api.py
shows when the API does that). The loop's real client runs over a fake Http.

First wait() alone, on that same answer; then a whole run through the loop's
own main(); then the control without the null."""

import tempfile
import traceback
from pathlib import Path

from loopkit import FakeAPI, FakeHttp, FakeMLflow, change, make, version

import flywheel_loop.__main__ as entry
from flywheel_loop.api import FlywheelAPI

STEP = {"files": {"AGENTS.md": "Cite the articles. score: 0.8"}, "change": change("no citations", "AGENTS.md: cite")}

print("--- wait() on a completed answer with tasks null ---")
backend = FakeAPI(FakeMLflow(), version())
backend.start("support", split="train")
http = FakeHttp(backend)
http.on_evaluation_get = lambda job_id, nth, row: {**row, "tasks": None} if nth == 1 else row
row = FlywheelAPI(http, sleep=http.sleeps.append, clock=lambda: 0.0).wait("support", "job1", 15, 5400)
print(f"wait() polled {http.gets['job1']} times, slept {http.sleeps}, returned state={row['state']} with {len(row['tasks'])} tasks")
print()


def run(null: bool) -> None:
    print(f"--- {'a run: the 2nd read of job1 (the adjust step) has tasks null' if null else 'control: every read has its tasks'} ---")
    with tempfile.TemporaryDirectory(prefix="cj-C-4-") as tmp:
        training, backend, mlflow, http = make(Path(tmp), [STEP], real_client=True, iterations=1, patience=1)
        http.on_evaluation_get = lambda job_id, nth, row: {**row, "tasks": None} if null and (job_id, nth) == ("job1", 2) else row
        entry.training_from = lambda env: training
        try:
            print("main() returned exit code:", entry.main())
        except Exception:
            print("main() raised:")
            print("".join(traceback.format_exc().splitlines(keepends=True)[-7:]).rstrip())
        parent = mlflow.by_name("training tr-1")
        print("reads of job1:", http.gets["job1"], "| brains scored:", [it.number for it in training.iterations], "of", 1 + training.plan.iterations)
        print("MLflow, the training's run: status", parent["status"], "| error tag:", parent["tags"].get("error"),
              "| stop_reason:", parent["tags"].get("stop_reason"))
    print()


run(null=True)
run(null=False)
