"""C-5, the loop's half: a use case whose eval.yaml has a judge named
`score`, with a mean (0.9) that differs from the reward.

First the function alone, as the finding gives it; then a whole training run
on the loop's test fakes, where the fake API adds that judge to every
evaluation. Brain v0 has reward 0.5, brain v1 has reward 0.4."""

import json
import tempfile
from pathlib import Path

from loopkit import HERE, JUDGES, FakeAPI, change, make, version

from flywheel_loop.controller import _score_metrics

results = {"train": {"reward": 0.4, "judges": [{"name": "score", "mean": 0.9}]}}
print(f"_score_metrics({results}) ->", _score_metrics(results))
print()


class ScoreJudgeAPI(FakeAPI):
    def _score(self, request):
        row = super()._score(request)
        for task in row["tasks"]:
            task["judges"]["score"] = {"value": 0.9, "rationale": "reads well", "error": None}
        row["judges"] = [*row["judges"], {"name": "score", "mean": 0.9}]
        return row


record = version()
record["judges"] = [*JUDGES, {"name": "score", "description": "Overall quality", "score_range": [0, 1]}]
STEP = {"files": {"AGENTS.md": "Be brief. score: 0.4"}, "change": change("too long", "AGENTS.md: brief")}

with tempfile.TemporaryDirectory(prefix="cj-C-5-") as tmp:
    training, api, mlflow, _ = make(Path(tmp), [STEP], api_cls=ScoreJudgeAPI, version_record=record, usecase="sample", iterations=1, patience=1)
    best = training.run()
    print()
    print("what the evaluations answered, and what the loop decided on:")
    for it in training.iterations:
        job = api.jobs[it.train_job]
        print(f"  brain v{it.number}: evaluation {job['id']} reward={job['reward']} judges={[(j['name'], j.get('mean')) for j in job['judges']]}"
              f" -> loop's train={it.train}, decision={it.decision}")
    print("what MLflow holds:")
    for number in (0, 1):
        run = mlflow.by_name(f"tr-1 v{number}")
        print(f"  run 'tr-1 v{number}': decision={run['tags']['decision']} metrics=", {k: v for k, v in sorted(run["metrics"].items()) if k.startswith("train/")})
    parent = mlflow.by_name("training tr-1")
    print("  run 'training tr-1': metrics=", parent["metrics"])
    (HERE / "C-5.mlflow-from-loop.json").write_text(json.dumps(mlflow.runs, indent=2))
