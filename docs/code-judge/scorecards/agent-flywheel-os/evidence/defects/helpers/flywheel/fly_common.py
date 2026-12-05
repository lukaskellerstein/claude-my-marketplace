"""Shared set-up of the FLY-* reproductions. It changes nothing in the tree:
it puts the unit and its tests on sys.path and builds a training run from
the project's own fakes (tests/conftest.py): FakeMLflow, FakeAPI and the
fake OpenCode script."""

from __future__ import annotations

import json
import os
import stat
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
RUN = HERE.parents[3]  # helpers/flywheel -> helpers -> defects -> evidence -> the run folder
UNIT = RUN / "clean" / "flywheel"
sys.path[:0] = [str(UNIT), str(UNIT / "tests")]

import conftest  # noqa: E402  the project's fakes
from flywheel_loop.adjust import Adjuster  # noqa: E402
from flywheel_loop.controller import Plan, Training  # noqa: E402

change = conftest.change


def fake_opencode(tmp: Path, *steps: dict) -> Path:
    """The project's stand-in for `opencode run`, with the edits its sessions make."""
    tmp.mkdir(parents=True, exist_ok=True)
    script = tmp / "opencode"
    script.write_text(conftest.FAKE_OPENCODE.format(python=sys.executable))
    script.chmod(script.stat().st_mode | stat.S_IEXEC)
    plan = tmp / "plan.json"
    plan.write_text(json.dumps(list(steps)))
    os.environ["FAKE_PLAN"] = str(plan)
    return script


def edits_left() -> int:
    """How many planned edits the fake OpenCode was never asked for."""
    return len(json.loads(Path(os.environ["FAKE_PLAN"]).read_text()))


def make_training(script, *, mlflow=None, api=None, api_cls=conftest.FakeAPI, iterations=2, patience=2, version=None):
    mlflow = mlflow or conftest.FakeMLflow()
    api = api or api_cls(mlflow, version or conftest.version())
    adjuster = Adjuster("enmaas-glm-5-3", "http://gateway:4000", 30, opencode=str(script))
    plan = Plan(usecase="support", training="tr-1", iterations=iterations, patience=patience, poll_s=0)
    return Training(plan, api, mlflow, adjuster), api, mlflow


def show_runs(mlflow) -> None:
    print("MLflow runs, as the project's FakeMLflow holds them:")
    for run_id, run in mlflow.runs.items():
        tags = run["tags"]
        extra = {k: tags[k] for k in ("decision", "error", "best_iteration", "stop_reason") if k in tags}
        print(f"  {run_id:<5} name={run['name']!r:<17} status={run['status']:<9} tags={extra}")
