"""C-2: one failed poll of the API while the loop waits for an evaluation.

The loop's real client (flywheel_loop.api.FlywheelAPI) runs over a fake Http.
The train evaluation of brain v0 (job1) answers `running` on the first poll.
With the fault, its second poll raises HttpError(502) once; every later poll
would answer the completed evaluation. The run goes through the loop's own
main() (flywheel_loop.__main__.main), with the fakes put in its place of
training_from. The control is the same run without the fault."""

import tempfile
from pathlib import Path

from loopkit import change, make

import flywheel_loop.__main__ as entry
from flywheel_loop.http import HttpError

STEP = {"files": {"AGENTS.md": "Cite the articles. score: 0.8"}, "change": change("no citations", "AGENTS.md: cite")}


def run(fault: bool) -> None:
    print(f"--- {'with one 502 on the second poll of job1' if fault else 'control: no fault'} ---")
    with tempfile.TemporaryDirectory(prefix="cj-C-2-") as tmp:
        training, backend, mlflow, http = make(Path(tmp), [STEP], real_client=True, iterations=1, patience=1)

        def on_get(job_id, nth, row):
            if job_id == "job1" and nth == 1:
                return {**row, "state": "running", "reward": None, "tasks": None}
            if job_id == "job1" and nth == 2 and fault:
                raise HttpError(502, f"flywheel API GET /api/usecases/support/evaluations/{job_id}: EvalHub answered 502: Bad Gateway")
            return row

        http.on_evaluation_get = on_get
        entry.training_from = lambda env: training
        code = entry.main()
        parent = mlflow.by_name("training tr-1")
        print("main() returned exit code:", code)
        print("polls of job1 (the train evaluation of brain v0):", http.gets.get("job1"))
        print("what job1 answers now, on one more poll:", backend.evaluation("support", "job1")["state"],
              "with", len(backend.evaluation("support", "job1")["tasks"]), "tasks")
        print("sleeps between polls:", http.sleeps)
        print("MLflow, the training's run: status", parent["status"], "| error tag:", parent["tags"].get("error"),
              "| stop_reason:", parent["tags"].get("stop_reason"))
        print("brains scored:", [it.number for it in training.iterations], "of", 1 + training.plan.iterations)
        print("evaluations started:", len(backend.starts), "| calls that stop one (DELETE):",
              sum(1 for method, _ in http.calls if method == "DELETE"))
    print()


run(fault=True)
run(fault=False)
