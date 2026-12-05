"""C-4, the API's half: when does GET /api/usecases/{name}/evaluations/{id}
answer a completed evaluation with "tasks": null?

A completed EvalHub job with its summary.yaml in MLflow (the tests' fakes).
Then a second app on the same store and the same EvalHub: the API pod after
a restart, its summary cache empty. MLflow fails one read with 503."""

import tempfile

import yaml
from apikit import AUTH, SUMMARY, SUMMARY_PATH, FakeEvalHub, FakeMLflow, RemoteError, _upload, sample_files, service


class FlakyMLflow(FakeMLflow):
    fail_reads = 0

    def raw(self, method, path, token, *, query=None, body=None):
        if self.fail_reads:
            self.fail_reads -= 1
            raise RemoteError(503, "MLflow answered 503: Service Unavailable")
        return super().raw(method, path, token, query=query, body=body)


def read(client, label):
    response = client.get("/api/usecases/sample/evaluations/job-1", headers=AUTH)
    row = response.json()
    tasks = row["tasks"]
    print(f"{label}: {response.status_code} state={row['state']} reward={row['reward']} "
          f"tasks={'null' if tasks is None else f'{len(tasks)} rows'} tasks_detail={row['tasks_detail']!r}")


evalhub, mlflow = FakeEvalHub(), FlakyMLflow({SUMMARY_PATH: yaml.safe_dump(SUMMARY).encode()})
with tempfile.TemporaryDirectory(prefix="cj-C-4-") as tmp:
    client = service(tmp, evalhub, mlflow)
    _upload(client, sample_files())
    started = client.post("/api/usecases/sample/evaluations", json={"split": "train"}, headers=AUTH)
    print("POST /api/usecases/sample/evaluations ->", started.status_code, started.json()["id"])
    evalhub.complete("job-1", 0.5, "run-1")
    read(client, "GET evaluations/job-1 (what wait() polls)             ")

    restarted = service(tmp, evalhub, mlflow)  # the pod after a restart: no cached summary
    mlflow.fail_reads = 1
    read(restarted, "GET again, API restarted, MLflow fails this one read  ")
    read(restarted, "GET once more, MLflow answers again                   ")
