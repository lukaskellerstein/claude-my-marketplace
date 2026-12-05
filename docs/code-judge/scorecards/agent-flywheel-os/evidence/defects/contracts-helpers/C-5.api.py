"""C-5, the API's half. First: does the import take an eval.yaml whose judge
is named `score`? (The tests' sample, its judge `style` renamed.) Then: the
MLflow runs that C-5.loop.py's training run wrote, served by the tests'
FakeTrainingMLflow in MLflow's REST shape, read through
GET /api/usecases/sample/trainings/tr-1."""

import json
import tempfile

from apikit import AUTH, HERE, FakeEvalHub, FakeTrainingMLflow, _run, _upload, sample_files, service

files = sample_files()
files["eval.yaml"] = files["eval.yaml"].replace(b"- name: style", b"- name: score").replace(b"style: 0.3", b"score: 0.3")

written = json.loads((HERE / "C-5.mlflow-from-loop.json").read_text())
runs = [
    _run(run_id, run["tags"], status=run["status"], end=1_762_528_742_000, params=run["params"], metrics=run["metrics"])
    for run_id, run in written.items()
]

with tempfile.TemporaryDirectory(prefix="cj-C-5-") as tmp:
    client = service(tmp, FakeEvalHub(), FakeTrainingMLflow(runs))
    _upload(client, files)  # asserts 201
    version = client.get("/api/usecases/sample/versions/1").json()
    print("import of the sample with a judge named score: 201; its judges:", [judge["name"] for judge in version["judges"]])
    print()
    response = client.get("/api/usecases/sample/trainings/tr-1", headers=AUTH)
    run = response.json()
    print("GET /api/usecases/sample/trainings/tr-1 ->", response.status_code)
    print("  best:", run["best"])
    for brain in run["brains"]:
        print(f"  brain v{brain['number']}: decision={brain['decision']} train={brain['train']} train_judges={brain['train_judges']}")
