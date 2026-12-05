"""C-6: an agent whose record says brain.trainable false, then a training
start that names it. The API as the tests' `trainer` fixture sets it up (the
real Job template, a fake Kubernetes); the agent is the tests' Codex record
with another name and that brain block."""

import copy
import json
import tempfile

from apikit import AUTH, CODEX, FakeEvalHub, FakeKube, FakeTrainingMLflow, _env, _upload, sample_files, service

frozen = {**copy.deepcopy(CODEX), "name": "frozen-codex", "title": "Frozen Codex", "brain": {"instructions_file": "AGENTS.md", "trainable": False}}
kube = FakeKube()
with tempfile.TemporaryDirectory(prefix="cj-C-6-") as tmp:
    client = service(tmp, FakeEvalHub(), FakeTrainingMLflow([]), kube)
    _upload(client, sample_files())

    response = client.post("/api/agents", json=frozen)
    print(f"POST /api/agents (name frozen-codex, brain {json.dumps(frozen['brain'])}) ->", response.status_code)
    print("GET /api/agents/frozen-codex -> brain:", json.dumps(client.get("/api/agents/frozen-codex").json()["brain"]))
    print()
    body = {"agent": "frozen-codex"}
    response = client.post("/api/usecases/sample/trainings", json=body, headers=AUTH)
    print(f"POST /api/usecases/sample/trainings {json.dumps(body)} ->", response.status_code)
    print("  answer:", json.dumps({k: response.json().get(k) for k in ("id", "state", "agent", "model", "iterations", "detail")}))
    print("  training Jobs created:", len(kube.jobs))
    for job in kube.jobs.values():
        print("  Job", job["metadata"]["name"], "env:", {k: v for k, v in _env(job).items() if k in ("USECASE", "AGENT", "MODEL", "ITERATIONS", "PATIENCE")})
