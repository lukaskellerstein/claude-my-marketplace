"""C-3, the API's half: a training start with only iterations 1, on the
tests' sample use case (it has an adjuster block and a train split), as the
tests' `trainer` fixture sets the API up (the real Job template, a fake
Kubernetes)."""

import json
import tempfile

from apikit import AUTH, FakeEvalHub, FakeKube, FakeTrainingMLflow, _env, _upload, sample_files, service

kube = FakeKube()
with tempfile.TemporaryDirectory(prefix="cj-C-3-") as tmp:
    client = service(tmp, FakeEvalHub(), FakeTrainingMLflow([]), kube)
    _upload(client, sample_files())
    version = client.get("/api/usecases/sample/versions/1").json()
    print("version 1 of sample: adjuster block", bool(version["usecase"].get("adjuster")), "| splits", version["tasks_per_split"])
    print()
    for body in ({"iterations": 1}, {"iterations": 1, "patience": 1}):
        response = client.post("/api/usecases/sample/trainings", json=body, headers=AUTH)
        print(f"POST /api/usecases/sample/trainings {json.dumps(body)} -> {response.status_code}")
        if response.status_code == 201:
            job = kube.jobs[response.json()["id"]]
            print("  Job env:", {k: v for k, v in _env(job).items() if k in ("ITERATIONS", "PATIENCE")})
        else:
            print("  body:", response.text)
        print("  Jobs created so far:", len(kube.jobs))
