"""C-7, the part that a local run can reach: the API takes an agent with
runner.type opencode, and an evaluation start that names it. Whether the
evaluation's pod has the opencode CLI cannot be seen here."""

import copy
import json
import tempfile

from apikit import AUTH, CODEX, FakeEvalHub, FakeMLflow, _upload, sample_files, service

agent = {
    **copy.deepcopy(CODEX),
    "name": "opencode",
    "title": "OpenCode",
    "framework": "OpenCode",
    "runner": {"type": "opencode", "env": {"OPENAI_API_KEY": "gateway-takes-no-key"}},
}
evalhub = FakeEvalHub()
with tempfile.TemporaryDirectory(prefix="cj-C-7-") as tmp:
    client = service(tmp, evalhub, FakeMLflow({}))
    _upload(client, sample_files())
    response = client.post("/api/agents", json=agent)
    print("POST /api/agents (runner.type opencode) ->", response.status_code)
    body = {"agent": "opencode"}
    response = client.post("/api/usecases/sample/evaluations", json=body, headers=AUTH)
    print(f"POST /api/usecases/sample/evaluations {json.dumps(body)} ->", response.status_code)
    sent = evalhub.calls[-1][4]
    print("the EvalHub job: provider_id =", sent["benchmarks"][0]["provider_id"], "| parameters.runner =", json.dumps(sent["benchmarks"][0]["parameters"]["runner"]))
