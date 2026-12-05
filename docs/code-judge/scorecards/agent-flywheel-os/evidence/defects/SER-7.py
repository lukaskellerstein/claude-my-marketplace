"""SER-7: an agent whose runner.env holds a token limit, added with Agents.add and POST /api/agents.

The gateway is the project's own tests/fixtures/gateway.yaml.
"""

import copy
import os
import sys
import tempfile
from pathlib import Path

UNIT = os.environ["UNIT"]
sys.path[:0] = [UNIT, os.path.join(UNIT, "tests")]

from fastapi.testclient import TestClient  # noqa: E402

from flywheel_api.agents import Agents  # noqa: E402
from flywheel_api.app import create_app  # noqa: E402
from flywheel_api.gateway import Gateway  # noqa: E402
from flywheel_api.registry import Registry  # noqa: E402
from flywheel_api.store import FileStore  # noqa: E402

GATEWAY = Path(UNIT) / "tests" / "fixtures" / "gateway.yaml"
AGENT = {
    "name": "cc2",
    "title": "CC",
    "runner": {"type": "claude-code", "env": {}},
    "brain": {"instructions_file": "CLAUDE.md"},
    "models": ["enmaas-glm-5-3"],
    "default_model": "enmaas-glm-5-3",
}
ENVS = [
    {},
    {"DISABLE_TELEMETRY": "1"},
    {"MAX_THINKING_TOKENS": "8000"},
    {"CLAUDE_CODE_MAX_OUTPUT_TOKENS": "16000"},
    {"ANTHROPIC_AUTH_TOKEN": "sk-a-real-key"},
]

for number, env in enumerate(ENVS):
    body = copy.deepcopy(AGENT)
    body["name"] = f"cc{number}"
    body["runner"]["env"] = env
    with tempfile.TemporaryDirectory() as tmp:
        store = FileStore(Path(tmp) / "store")
        agents = Agents(store, Gateway(GATEWAY))
        client = TestClient(create_app(Registry(store), agents=agents), raise_server_exceptions=False)
        response = client.post("/api/agents", json=body)
        print(f"runner.env = {env}")
        print(f"  POST /api/agents -> {response.status_code}  {response.text[:230]}")
        try:
            agents.add(copy.deepcopy(body) | {"name": f"dd{number}"})
            print("  Agents.add: stored")
        except Exception as exc:  # noqa: BLE001
            print(f"  Agents.add: {type(exc).__name__}: {exc}")
