"""SER-2: caller B, whom MLflow refuses with 403, reads a job and a task
before and after caller A, whom MLflow accepts, has read them.

EvalHub and MLflow are the fakes of the project's own tests/test_evaluations.py;
the MLflow fake answers 403 to B's token on every call.
"""

import copy
import json
import os
import sys
import tempfile
from pathlib import Path

UNIT = os.environ["UNIT"]
sys.path[:0] = [UNIT, os.path.join(UNIT, "tests")]

import yaml  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from helpers import FIXTURE, tar_gz  # noqa: E402
from test_evaluations import (  # noqa: E402
    ANSWER,
    CASE,
    CLAUDE,
    CODEX,
    EVAL_ADDITIONS,
    EVENTS,
    GATEWAY,
    RUN_RESULT,
    SETTINGS,
    SUMMARY,
    SUMMARY_PATH,
    FakeEvalHub,
    FakeMLflow,
)

from flywheel_api.agents import Agents  # noqa: E402
from flywheel_api.app import create_app  # noqa: E402
from flywheel_api.evaluations import Evaluations  # noqa: E402
from flywheel_api.files import read_folder  # noqa: E402
from flywheel_api.gateway import Gateway  # noqa: E402
from flywheel_api.registry import Registry  # noqa: E402
from flywheel_api.remote import RemoteError  # noqa: E402
from flywheel_api.store import FileStore  # noqa: E402

A = {"Authorization": "Bearer token-of-A"}
B = {"Authorization": "Bearer token-of-B"}
JOB = "/api/usecases/sample/evaluations/job-1"
TASK = JOB + "/tasks/export-data"


class RefusingMLflow(FakeMLflow):
    """MLflow accepts every token but B's, which it answers with 403."""

    def json(self, method, path, token, *, query=None, body=None):
        self._refuse(method, path, token)
        return super().json(method, path, token, query=query, body=body)

    def raw(self, method, path, token, *, query=None, body=None):
        self._refuse(method, path, token)
        return super().raw(method, path, token, query=query, body=body)

    def _refuse(self, method, path, token):
        if token == "token-of-B":
            self.calls.append((method, path, token))
            raise RemoteError(403, "MLflow answered 403: Permission denied")


def service(tmp: str):
    """The API with the sample use case and one ended job that has its MLflow run."""
    evalhub = FakeEvalHub()
    mlflow = RefusingMLflow({SUMMARY_PATH: yaml.safe_dump(SUMMARY).encode()})
    store = FileStore(Path(tmp) / "store")
    registry = Registry(store)
    agents = Agents(store, Gateway(GATEWAY))
    for agent in (CODEX, CLAUDE):
        agents.add(copy.deepcopy(agent))
    client = TestClient(create_app(registry, Evaluations(registry, agents, evalhub, mlflow, SETTINGS), agents))
    files = read_folder(FIXTURE)
    files["eval.yaml"] += EVAL_ADDITIONS
    upload = {"file": ("s.tar.gz", tar_gz(files), "application/gzip")}
    assert client.post("/api/usecases/sample/imports", files=upload).status_code == 201
    assert client.post("/api/usecases/sample/evaluations", headers=A).status_code == 201
    evalhub.complete("job-1", 0.5, "run-1")
    mlflow.files.update({
        f"{CASE}/run_result.json": json.dumps(RUN_RESULT).encode(),
        f"{CASE}/events.json": json.dumps(EVENTS).encode(),
        f"{CASE}/output/answer.md": ANSWER.encode(),
    })
    mlflow.calls.clear()
    return client, mlflow


def show(who: str, client: TestClient, headers: dict) -> None:
    job = client.get(JOB, headers=headers)
    body = job.json()
    print(f"  {who} GET {JOB} -> {job.status_code}")
    print(f"      tasks_detail: {body.get('tasks_detail')!r}")
    print(f"      tasks: {json.dumps(body.get('tasks'))}")
    task = client.get(TASK, headers=headers)
    body = task.json()
    print(f"  {who} GET {TASK} -> {task.status_code}")
    if task.status_code != 200:
        print(f"      body: {json.dumps(body)}")
        return
    print(f"      task (verdicts, rationales): {json.dumps(body['task'])}")
    print(f"      answer: {json.dumps(body['answer'])}")
    print(f"      steps: {len(body['steps'])}, the first: {json.dumps(body['steps'][0])}")
    print(f"      run (cost): {json.dumps(body['run'])}")


def calls_of(mlflow: FakeMLflow, token: str) -> list:
    return [(method, path) for method, path, used in mlflow.calls if used == token]


with tempfile.TemporaryDirectory() as tmp:
    print("1. B alone, on a fresh API: nobody has read the job before")
    client, mlflow = service(tmp)
    show("B", client, B)
    print(f"  MLflow calls with B's token: {len(calls_of(mlflow, 'token-of-B'))}, each answered 403")

with tempfile.TemporaryDirectory() as tmp:
    print("\n2. A first, then B, on a fresh API")
    client, mlflow = service(tmp)
    show("A", client, A)
    print(f"  MLflow calls with A's token: {len(calls_of(mlflow, 'token-of-A'))}")
    mlflow.calls.clear()
    show("B", client, B)
    print(f"  MLflow calls with B's token after A's reads: {calls_of(mlflow, 'token-of-B')}")
    print(f"  MLflow calls at all during B's reads: {len(mlflow.calls)}")
