"""SER-3: the real Remote reads a file whose name has a space or a non-ASCII letter.

Part 1 is the reviewer's call: Remote('MLflow', 'http://127.0.0.1:9').raw(...).
Part 2 is the task route with the real Remote for MLflow. MLflow itself is a
fake: a small HTTP server on 127.0.0.1 inside this script, which answers
with the FakeMLflow of the project's own tests. EvalHub is the tests' fake.
"""

import copy
import json
import os
import sys
import tempfile
import threading
import traceback
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

UNIT = os.environ["UNIT"]
sys.path[:0] = [UNIT, os.path.join(UNIT, "tests")]

import yaml  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from helpers import FIXTURE, tar_gz  # noqa: E402
from test_evaluations import (  # noqa: E402
    CASE,
    CLAUDE,
    CODEX,
    EVAL_ADDITIONS,
    GATEWAY,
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
from flywheel_api.remote import Remote, RemoteError  # noqa: E402
from flywheel_api.store import FileStore  # noqa: E402

AUTH = {"Authorization": "Bearer caller-token"}
ARTIFACT = "/api/2.0/mlflow-artifacts/artifacts/1/r/artifacts/run/cases/t1/output/"

print("1. Remote('MLflow', 'http://127.0.0.1:9').raw('GET', <path>, 'tok')")
for name in ("answer.md", "final report.md", "résumé.md"):
    try:
        Remote("MLflow", "http://127.0.0.1:9").raw("GET", ARTIFACT + name, "tok")
    except RemoteError as exc:
        print(f"  {name!r}: RemoteError({exc.status}): {exc}   <- the error the API turns into an answer")
    except Exception as exc:  # noqa: BLE001
        print(f"  {name!r}: {type(exc).__module__}.{type(exc).__name__}: {exc}   <- not a RemoteError")


def serve(fake: FakeMLflow) -> ThreadingHTTPServer:
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            url = urllib.parse.urlsplit(self.path)
            path = urllib.parse.unquote(url.path)
            query = dict(urllib.parse.parse_qsl(url.query))
            try:
                if path.startswith("/api/2.0/mlflow-artifacts/"):
                    body = fake.raw("GET", path, "tok")
                else:
                    body = json.dumps(fake.json("GET", path, "tok", query=query)).encode()
                status = 200
            except RemoteError as exc:
                status, body = exc.status, json.dumps({"message": str(exc)}).encode()
            self.send_response(status)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def route(output_name: str) -> None:
    """GET the task page of a job whose agent left *output_name* in the outputs folder."""
    fake = FakeMLflow({SUMMARY_PATH: yaml.safe_dump(SUMMARY).encode(), f"{CASE}/output/{output_name}": b"The answer."})
    server = serve(fake)
    try:
        with tempfile.TemporaryDirectory() as tmp:
            evalhub = FakeEvalHub()
            store = FileStore(Path(tmp) / "store")
            registry = Registry(store)
            agents = Agents(store, Gateway(GATEWAY))
            for agent in (CODEX, CLAUDE):
                agents.add(copy.deepcopy(agent))
            mlflow = Remote("MLflow", f"http://127.0.0.1:{server.server_address[1]}")
            evaluations = Evaluations(registry, agents, evalhub, mlflow, SETTINGS)
            client = TestClient(create_app(registry, evaluations, agents), raise_server_exceptions=False)
            files = read_folder(FIXTURE)
            files["eval.yaml"] += EVAL_ADDITIONS
            upload = {"file": ("s.tar.gz", tar_gz(files), "application/gzip")}
            assert client.post("/api/usecases/sample/imports", files=upload).status_code == 201
            assert client.post("/api/usecases/sample/evaluations", headers=AUTH).status_code == 201
            evalhub.complete("job-1", 0.5, "run-1")
            for attempt in (1, 2):
                response = client.get("/api/usecases/sample/evaluations/job-1/tasks/export-data", headers=AUTH)
                text = response.text if response.status_code != 200 else json.dumps(response.json()["answer"], ensure_ascii=False)
                print(f"  output/{output_name!r}, request {attempt}: {response.status_code}  {text}")
            try:
                evaluations.task("sample", "job-1", "export-data", "caller-token")
            except Exception:  # noqa: BLE001
                print("    the same read, called directly: " + traceback.format_exc().strip().splitlines()[-1])
    finally:
        server.shutdown()
        server.server_close()


print("\n2. GET /api/usecases/sample/evaluations/job-1/tasks/export-data, MLflow read with the real Remote")
for name in ("answer.md", "final report.md", "résumé.md"):
    route(name)
