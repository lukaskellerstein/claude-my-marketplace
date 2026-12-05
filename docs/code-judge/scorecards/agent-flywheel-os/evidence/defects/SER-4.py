"""SER-4: the sample's eval.yaml with 'runner: codex' (a string) or 'models: gpt', imported and then read.

EvalHub and MLflow are the fakes of the project's own tests/test_evaluations.py.
"""

import copy
import os
import sys
import tempfile
import traceback
from pathlib import Path

UNIT = os.environ["UNIT"]
sys.path[:0] = [UNIT, os.path.join(UNIT, "tests")]

from fastapi.testclient import TestClient  # noqa: E402
from helpers import FIXTURE, tar_gz  # noqa: E402
from test_evaluations import CLAUDE, CODEX, GATEWAY, SETTINGS, FakeEvalHub, FakeMLflow  # noqa: E402

from flywheel_api.agents import Agents  # noqa: E402
from flywheel_api.app import create_app  # noqa: E402
from flywheel_api.evaluations import Evaluations  # noqa: E402
from flywheel_api.files import read_folder  # noqa: E402
from flywheel_api.gateway import Gateway  # noqa: E402
from flywheel_api.registry import Registry  # noqa: E402
from flywheel_api.store import FileStore  # noqa: E402

AUTH = {"Authorization": "Bearer caller-token"}


def run(line: bytes | None) -> None:
    print(f"\neval.yaml of the sample{' + ' + repr(line.decode()) if line else ', unchanged (the control)'}")
    with tempfile.TemporaryDirectory() as tmp:
        evalhub = FakeEvalHub()
        store = FileStore(Path(tmp) / "store")
        registry = Registry(store)
        agents = Agents(store, Gateway(GATEWAY))
        for agent in (CODEX, CLAUDE):
            agents.add(copy.deepcopy(agent))
        evaluations = Evaluations(registry, agents, evalhub, FakeMLflow({}), SETTINGS)
        client = TestClient(create_app(registry, evaluations, agents), raise_server_exceptions=False)
        files = read_folder(FIXTURE)
        if line:
            files["eval.yaml"] += b"\n" + line + b"\n"
        upload = {"file": ("s.tar.gz", tar_gz(files), "application/gzip")}
        response = client.post("/api/usecases/sample/imports", files=upload)
        print(f"  POST /api/usecases/sample/imports -> {response.status_code}  status={response.json().get('status')!r}")
        for method, path, kwargs in (
            ("GET", "/api/usecases/sample/versions/1", {}),
            ("GET", "/api/usecases/sample/versions/1", {}),
            ("POST", "/api/usecases/sample/evaluations", {"headers": AUTH, "json": {"agent": "codex"}}),
            ("POST", "/api/usecases/sample/evaluations", {"headers": AUTH}),
            ("POST", "/api/usecases/sample/trainings", {"headers": AUTH, "json": {"agent": "codex"}}),
        ):
            response = client.request(method, path, **kwargs)
            body = kwargs.get("json", "")
            print(f"  {method} {path} {body} -> {response.status_code}  {response.text[:110]}")
        try:
            registry.version("sample", 1)
        except Exception:  # noqa: BLE001
            print("  registry.version('sample', 1): " + traceback.format_exc().strip().splitlines()[-1])


run(None)
run(b"runner: codex")
run(b"models: gpt")
