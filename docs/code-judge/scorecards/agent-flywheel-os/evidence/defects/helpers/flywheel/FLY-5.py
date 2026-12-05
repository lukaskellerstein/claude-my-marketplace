"""FLY-5: an MLflow error in the last step leaves the training's run RUNNING."""

import tempfile
from pathlib import Path

import fly_common
import conftest
from flywheel_loop import __main__ as entry
from flywheel_loop.http import HttpError


class LastStepFails(conftest.FakeMLflow):
    """The project's FakeMLflow; MLflow answers one call of _finish with 500,
    raised as flywheel_loop.http.Http raises it."""

    def __init__(self, fail: str):
        super().__init__()
        self.fail = fail

    def upload(self, run_id, folder, artifact_path):
        if self.fail == "upload" and artifact_path == "brain" and self.runs[run_id]["name"].startswith("training "):
            raise HttpError(500, "MLflow PUT /api/2.0/mlflow-artifacts/artifacts/7/run1/artifacts/brain/AGENTS.md: Internal Server Error")
        super().upload(run_id, folder, artifact_path)

    def log(self, run_id, *, metrics=None, params=None, tags=None):
        if self.fail == "log-batch" and tags and "best_iteration" in tags:
            raise HttpError(500, "MLflow POST /api/2.0/mlflow/runs/log-batch: Internal Server Error")
        super().log(run_id, metrics=metrics, params=params, tags=tags)


for fail in ("upload", "log-batch"):
    print(f"== MLflow answers 500 to the {fail} of the best brain's record in _finish")
    with tempfile.TemporaryDirectory(prefix="fly5-") as tmp:
        script = fly_common.fake_opencode(
            Path(tmp), {"files": {"AGENTS.md": "Cite the articles. score: 0.8"}, "change": fly_common.change("no citations", "AGENTS.md: cite")}
        )
        training, api, mlflow = fly_common.make_training(script, mlflow=LastStepFails(fail), iterations=1)
        entry.training_from = lambda env, training=training: training  # main() runs this training, not one built from env
        code = entry.main()
    print(f"main() returned {code}  (the process's exit code)")
    print(f"brains scored: {[(f'v{it.number}', it.train, it.decision) for it in training.iterations]}")
    fly_common.show_runs(mlflow)
    parent = mlflow.by_name("training tr-1")
    print(
        f"RESULT: the training's run has status {parent['status']}, "
        f"error tag: {parent['tags'].get('error')!r}, best_iteration tag: {parent['tags'].get('best_iteration')!r}\n"
    )
