"""Reproducer helpers (unit contracts) for the training loop (flywheel/).

Nothing here is in the tree. The tree is only imported: the loop's own code
(flywheel_loop) and the fakes of its own tests (flywheel/tests/conftest.py:
FakeMLflow, FakeAPI and the fake OpenCode script). FakeHttp below lets the
loop's real client (flywheel_loop.api.FlywheelAPI) talk to that FakeAPI.
"""

from __future__ import annotations

import json
import os
import stat
import sys
from pathlib import Path

sys.dont_write_bytecode = True
TREE = Path(os.environ["TREE"])
HERE = Path(__file__).parent
sys.path[:0] = [str(TREE / "flywheel"), str(TREE / "flywheel" / "tests")]

from conftest import DEFINITION, FAKE_OPENCODE, JUDGES, TASKS, FakeAPI, FakeMLflow, version  # noqa: E402,F401

from flywheel_loop.adjust import Adjuster  # noqa: E402
from flywheel_loop.api import FlywheelAPI  # noqa: E402
from flywheel_loop.controller import Plan, Training  # noqa: E402


def fake_opencode(tmp: Path, *steps: dict) -> Path:
    """The tests' stand-in for `opencode run`: each session takes the next edit."""
    script = tmp / "opencode"
    script.write_text(FAKE_OPENCODE.format(python=sys.executable))
    script.chmod(script.stat().st_mode | stat.S_IEXEC)
    plan = tmp / "plan.json"
    plan.write_text(json.dumps(list(steps)))
    os.environ["FAKE_PLAN"] = str(plan)
    return script


def change(hypothesis: str, what: str) -> str:
    return f"Hypothesis: {hypothesis}\nChange: {what}\n"


class FakeHttp:
    """The flywheel API's routes as the loop calls them, answered by FakeAPI.

    `on_evaluation_get(job_id, nth_get_of_that_job, row)` may change one
    answer of GET /api/usecases/{name}/evaluations/{id}, or raise.
    """

    def __init__(self, backend: FakeAPI):
        self.backend = backend
        self.calls: list[tuple[str, str]] = []
        self.gets: dict[str, int] = {}
        self.sleeps: list[float] = []
        self.on_evaluation_get = None

    def json(self, method, path, body=None, query=None):
        self.calls.append((method, path))
        parts = path.strip("/").split("/")
        assert parts[:2] == ["api", "usecases"], path
        name, rest = parts[2], parts[3:]
        if method == "GET" and not rest:
            return {"name": name, "current": self.backend.version_record["number"]}
        if method == "GET" and rest[0] == "versions":
            return self.backend.version(name, int(rest[1]))
        if method == "POST" and rest == ["evaluations"]:
            request = {key: body.get(key) for key in ("version", "split", "agent", "model", "brain", "training")}
            return self.backend.start(name, **request)
        if method == "GET" and len(rest) == 2 and rest[0] == "evaluations":
            job_id = rest[1]
            self.gets[job_id] = self.gets.get(job_id, 0) + 1
            row = self.backend.evaluation(name, job_id)
            if self.on_evaluation_get:
                return self.on_evaluation_get(job_id, self.gets[job_id], row)
            return row
        if method == "GET" and len(rest) == 4 and rest[2] == "tasks":
            return self.backend.task(name, rest[1], rest[3])
        raise AssertionError(f"unexpected call {method} {path}")


def make(tmp: Path, steps, *, real_client=False, api_cls=FakeAPI, version_record=None, usecase="support", **plan):
    """A Training as the loop's tests build it; with real_client the loop's
    own FlywheelAPI runs over FakeHttp instead of the FakeAPI directly."""
    mlflow = FakeMLflow()
    backend = api_cls(mlflow, version_record or version())
    http = FakeHttp(backend)
    api = FlywheelAPI(http, sleep=http.sleeps.append, clock=lambda: 0.0) if real_client else backend
    adjuster = Adjuster("enmaas-glm-5-3", "http://gateway:4000", 30, opencode=str(fake_opencode(tmp, *steps)))
    training = Training(Plan(usecase=usecase, training="tr-1", poll_s=15, **plan), api, mlflow, adjuster)
    return training, backend, mlflow, http
