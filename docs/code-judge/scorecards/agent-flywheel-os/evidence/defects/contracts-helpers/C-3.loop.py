"""C-3, the loop's half: the loop itself takes ITERATIONS=1 without PATIENCE.
The env is the one of deploy/flywheel/training-job.yaml (the Job template
that the API fills in), read through the loop's own plan_from; then a run
with that plan, on the loop's test fakes."""

import dataclasses
import tempfile
from pathlib import Path

import yaml
from loopkit import TREE, change, make

from flywheel_loop.__main__ import plan_from

template = yaml.safe_load((TREE / "deploy/flywheel/training-job.yaml").read_text())
env = {item["name"]: item.get("value") for item in template["spec"]["template"]["spec"]["containers"][0]["env"]}
print("env of deploy/flywheel/training-job.yaml:", env)
env = {key: value for key, value in env.items() if value is not None} | {"TRAINING_ID": "training-x"}
plan = plan_from(env)
print(f"plan_from(that env): iterations={plan.iterations} patience={plan.patience}")
print()

STEP = {"files": {"AGENTS.md": "Cite the articles. score: 0.8"}, "change": change("no citations", "AGENTS.md: cite")}
with tempfile.TemporaryDirectory(prefix="cj-C-3-") as tmp:
    training, _, mlflow, _ = make(Path(tmp), [STEP], iterations=plan.iterations, patience=plan.patience)
    best = training.run()
    parent = mlflow.by_name("training tr-1")
    print()
    print("the plan that ran:", {k: v for k, v in dataclasses.asdict(training.plan).items() if k in ("iterations", "patience")})
    print("MLflow, the training's run: status", parent["status"], "| stop_reason:", parent["tags"]["stop_reason"],
          "| params:", {k: parent["params"][k] for k in ("iterations", "patience")})
