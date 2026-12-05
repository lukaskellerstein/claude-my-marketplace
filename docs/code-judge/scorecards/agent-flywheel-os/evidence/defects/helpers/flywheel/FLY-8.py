"""FLY-8: a judge named score overwrites the split's reward metric."""

import fly_common
import conftest
from flywheel_loop.controller import _score_metrics

row = {"reward": 0.8, "judges": [{"name": "score", "mean": 0.2}]}
print(f"1. _score_metrics({{'train': {row}}})")
print(f"   = {_score_metrics({'train': row})}")
other = {"reward": 0.8, "judges": [{"name": "quality", "mean": 0.2}]}
print(f"   control, the judge named quality: {_score_metrics({'train': other})}")


class ScoreJudgeAPI(conftest.FakeAPI):
    """The project's FakeAPI, for a use case whose only judge is named score."""

    def _score(self, request):
        row = super()._score(request)
        row["reward"] = 0.8 if request["split"] == "train" else 0.7
        row["judges"] = [{"name": "score", "mean": 0.2}]
        for task in row["tasks"]:
            task["reward"] = row["reward"]
            task["judges"] = {"score": {"value": 0.2, "rationale": "weak answer", "error": None}}
        return row


print("\n2. a whole training run (0 adjust steps, so only brain v0 is scored) on that use case")
version = conftest.version() | {"judges": [{"name": "score", "description": "Overall quality", "score_range": [0, 1]}]}
training, api, mlflow = fly_common.make_training("opencode-is-not-called", api_cls=ScoreJudgeAPI, iterations=0, version=version)
best = training.run()
child, parent = mlflow.by_name("tr-1 v0"), mlflow.by_name("training tr-1")
print(f"   the train evaluation row: reward={api.jobs[best.train_job]['reward']} judges={api.jobs[best.train_job]['judges']}")
print(f"   brain v0's run in MLflow, metrics: {child['metrics']}")
print(f"   the training's run in MLflow, metrics: {parent['metrics']}")
print(f"\nRESULT: train reward {best.train}, but the brain's run shows train/score = {child['metrics']['train/score']}")
