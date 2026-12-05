"""FLY-2: one failed poll of an evaluation ends the whole training run."""

import email.message
import io
import json
import tempfile
import urllib.error
from pathlib import Path

import fly_common
import conftest
from flywheel_loop.api import FlywheelAPI
from flywheel_loop.http import Http, HttpError


class Response:
    def __init__(self, data: bytes):
        self.data = data

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def read(self) -> bytes:
        return self.data


class Opener:
    """Stands in for urllib's opener inside the project's Http: answers in order, the last one for ever."""

    def __init__(self, answers):
        self.answers = list(answers)
        self.calls = 0

    def open(self, request, timeout=None):
        self.calls += 1
        answer = self.answers.pop(0) if len(self.answers) > 1 else self.answers[0]
        shown = answer if isinstance(answer, dict) else repr(answer)
        print(f"   poll {self.calls}: {request.get_method()} {request.full_url} -> {shown}")
        if isinstance(answer, Exception):
            raise answer
        return Response(json.dumps(answer).encode())


URL = "http://flywheel-api.agent-flywheel.svc:8080"
DONE = {"id": "job1", "state": "completed", "tasks": [], "reward": 1.0}


def one_bad_poll(tmp: Path, title: str, bad: Exception) -> None:
    print(f"== 1. FlywheelAPI.wait over the project's Http; {title}")
    token = tmp / "token"
    token.write_text("sa-token\n")
    http = Http("flywheel API", URL, token)
    http._opener = Opener([{"id": "job1", "state": "running"}, bad, DONE])
    api = FlywheelAPI(http, sleep=lambda s: None)
    try:
        row = api.wait("support", "job1", 15, 5400)
        print(f"   wait returned state {row['state']}")
    except HttpError as exc:
        print(f"   wait raised HttpError: {exc}")
    print("   the next poll, had wait made it:")
    print(f"   the evaluation's state: {api.evaluation('support', 'job1')['state']}\n")


class RoutedHttp:
    """Http.json for the real FlywheelAPI, answered by the project's FakeAPI.
    The first GET of one evaluation fails as Http.raw raises a 503; every later one answers."""

    def __init__(self, fake: conftest.FakeAPI, fail_first_get_of: str):
        self.fake = fake
        self.fail = {fail_first_get_of}
        self.log: list[str] = []

    def json(self, method, path, body=None, query=None):
        parts = path.strip("/").split("/")  # api, usecases, <usecase>, ...
        usecase, rest = parts[2], parts[3:]
        if method == "GET" and not rest:
            return {"current": 1}
        if method == "GET" and rest[0] == "versions":
            return self.fake.version_record
        if method == "POST" and rest == ["evaluations"]:
            return self.fake.start(usecase, **body)
        if method == "GET" and rest[0] == "evaluations" and len(rest) == 2:
            if rest[1] in self.fail:
                self.fail.discard(rest[1])
                self.log.append(f"GET {path} -> 503")
                raise HttpError(503, f"flywheel API GET {path}: Service Unavailable")
            self.log.append(f"GET {path} -> 200 state {self.fake.jobs[rest[1]]['state']}")
            return self.fake.evaluation(usecase, rest[1])
        if method == "GET" and rest[0] == "evaluations" and rest[2] == "tasks":
            return self.fake.task(usecase, rest[1], rest[3])
        raise AssertionError(f"no route for {method} {path}")


with tempfile.TemporaryDirectory(prefix="fly2-") as tmp:
    tmp = Path(tmp)
    refused = urllib.error.URLError(ConnectionRefusedError(61, "Connection refused"))
    unavailable = urllib.error.HTTPError(f"{URL}/api/usecases/support/evaluations/job1", 503, "Service Unavailable", email.message.Message(), io.BytesIO(b"no healthy upstream"))
    one_bad_poll(tmp, "the API answers the second poll with 503", unavailable)
    one_bad_poll(tmp, "the second poll's connection is refused (the pod restarts)", refused)

    print("== 2. a whole training run of 3 iterations; the first poll of job3 (brain v1's train evaluation) gets 503")
    edit = {"files": {"AGENTS.md": "Cite the articles. score: 0.8"}, "change": fly_common.change("no citations", "AGENTS.md: cite")}
    script = fly_common.fake_opencode(tmp / "oc", edit, edit | {"files": {"AGENTS.md": "score: 0.9"}}, edit | {"files": {"AGENTS.md": "score: 0.95"}})
    mlflow = conftest.FakeMLflow()
    fake = conftest.FakeAPI(mlflow, conftest.version())
    routed = RoutedHttp(fake, "job3")
    training, api, mlflow = fly_common.make_training(script, mlflow=mlflow, api=FlywheelAPI(routed, sleep=lambda s: None), iterations=3)
    try:
        training.run()
        print("training.run() returned")
    except HttpError as exc:
        print(f"training.run() raised HttpError: {exc}")
    print("the polls of evaluations:")
    for line in routed.log:
        print(f"   {line}")
    fly_common.show_runs(mlflow)
    print(f"brains scored: {[(f'v{it.number}', it.train, it.decision) for it in training.iterations]}")
    print(f"adjust steps that never ran: {fly_common.edits_left()} of 3")
    again = api.evaluation("support", "job3")
    print(f"job3 polled once more: state {again['state']}, reward {again['reward']}")
    print(f"\nRESULT: one 503 on a poll, training status {mlflow.by_name('training tr-1')['status']}, while the evaluation is {again['state']}")
