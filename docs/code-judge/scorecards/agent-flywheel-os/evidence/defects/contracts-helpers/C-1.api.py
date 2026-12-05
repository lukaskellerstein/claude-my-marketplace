"""C-1, the API's half, with the agent records and the gateway config of
deploy/: what a training start for claude-code gives the Job, and what the
evaluation of the loop's brain (C-1.loop.py's upload) sends to EvalHub."""

import json
import tempfile

from apikit import AUTH, HERE, FakeEvalHub, FakeKube, FakeTrainingMLflow, _env, _run, _upload, sample_files, service

from flywheel_api.runfiles import RunFiles

brain = json.loads((HERE / "C-1.brain-from-loop.json").read_text())
run_id = brain["run_id"]
mlflow = FakeTrainingMLflow(
    [_run(run_id, {"kind": "iteration", "training": "training-t0000", "iteration": "1"})],
    {(run_id, path): text.encode() for path, text in brain["files"].items()},
)
kube, evalhub = FakeKube(), FakeEvalHub()

with tempfile.TemporaryDirectory(prefix="cj-C-1-") as tmp:
    client = service(tmp, evalhub, mlflow, kube, deploy_agents=True)
    _upload(client, sample_files())

    agent = client.get("/api/agents/claude-code").json()
    print("GET /api/agents/claude-code -> brain:", json.dumps(agent["brain"]))

    response = client.post("/api/usecases/sample/trainings", json={"agent": "claude-code"}, headers=AUTH)
    print('POST /api/usecases/sample/trainings {"agent": "claude-code"} ->', response.status_code)
    [job] = kube.jobs.values()
    print("the training Job's env:", json.dumps(_env(job)))
    print("does the Job's env name CLAUDE.md or .claude/skills/ anywhere?", "CLAUDE.md" in json.dumps(job) or ".claude" in json.dumps(job))
    print()

    body = {"agent": "claude-code", "split": "train", "brain": f"runs:/{run_id}/brain", "training": response.json()["id"]}
    response = client.post("/api/usecases/sample/evaluations", json=body, headers=AUTH)
    print(f"POST /api/usecases/sample/evaluations {json.dumps(body)} ->", response.status_code)
    sent = evalhub.calls[-1][4]
    parameters = sent["benchmarks"][0]["parameters"]
    print("the EvalHub job: parameters.runner.type =", parameters["runner"]["type"])
    print("the EvalHub job: parameters.brain       =", parameters["brain"])
    print("the files of that MLflow folder (what the adapter is given as the brain):")
    for path in RunFiles(mlflow).paths(run_id, "brain", "caller-token"):
        print("  " + path)
