"""Reproducer helpers (unit contracts) for the flywheel API (services/flywheel-api/).

Nothing here is in the tree. The tree is only imported: the API's own code
(flywheel_api) and the fakes of its own tests (tests/test_evaluations.py and
tests/test_trainings.py: FakeEvalHub, FakeMLflow, FakeTrainingMLflow,
FakeKube). `service` is the tests' `_service` with two options more: the
agent records of deploy/ and a second app on the same store (a restarted pod).
"""

from __future__ import annotations

import copy
import json
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True
TREE = Path(os.environ["TREE"])
HERE = Path(__file__).parent
API = TREE / "services" / "flywheel-api"
sys.path[:0] = [str(API), str(API / "tests")]

import yaml  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from helpers import FIXTURE  # noqa: E402
from test_agents import CODEX, GATEWAY  # noqa: E402,F401
from test_evaluations import (  # noqa: E402,F401
    AUTH,
    CLAUDE,
    EVAL_ADDITIONS,
    SETTINGS,
    SUMMARY,
    SUMMARY_PATH,
    TOKEN,
    FakeEvalHub,
    FakeMLflow,
    _upload,
)
from test_trainings import TEMPLATE, FakeKube, FakeTrainingMLflow, _env, _run  # noqa: E402,F401

from flywheel_api.agents import Agents  # noqa: E402
from flywheel_api.app import create_app  # noqa: E402
from flywheel_api.evaluations import Evaluations  # noqa: E402
from flywheel_api.files import read_folder  # noqa: E402
from flywheel_api.gateway import Gateway  # noqa: E402
from flywheel_api.launcher import Launcher  # noqa: E402
from flywheel_api.problems import Conflict  # noqa: E402
from flywheel_api.registry import Registry  # noqa: E402
from flywheel_api.remote import RemoteError  # noqa: E402,F401
from flywheel_api.store import FileStore  # noqa: E402

DEPLOY_AGENTS = TREE / "deploy" / "flywheel-api" / "agents"
DEPLOY_GATEWAY = TREE / "deploy" / "gateway" / "config" / "litellm.yaml"


def service(root, evalhub, mlflow, kube=None, *, deploy_agents=False) -> TestClient:
    """The API on a file store under *root*, with Codex and Claude Code in
    AI hub > Agents: the tests' records, or with deploy_agents the records and
    the gateway config that deploy/ ships."""
    store = FileStore(Path(root) / "store")
    registry = Registry(store)
    if deploy_agents:
        agents = Agents(store, Gateway(DEPLOY_GATEWAY))
        records = [json.loads(path.read_text()) for path in sorted(DEPLOY_AGENTS.glob("*.json"))]
    else:
        agents = Agents(store, Gateway(GATEWAY))
        records = [CODEX, CLAUDE]
    for record in records:
        try:
            agents.add(copy.deepcopy(record))
        except Conflict:  # a second app on the same store finds them there
            pass
    evaluations = Evaluations(registry, agents, evalhub, mlflow, SETTINGS)
    launcher = Launcher(kube, "agent-flywheel", yaml.safe_load(TEMPLATE.read_text())) if kube is not None else None
    return TestClient(create_app(registry, evaluations, agents, launcher=launcher))


def sample_files() -> dict:
    """The tests' sample use case, with the tests' additions to eval.yaml."""
    files = read_folder(FIXTURE)
    files["eval.yaml"] = files["eval.yaml"] + EVAL_ADDITIONS
    return files


def show(label: str, value) -> None:
    text = value if isinstance(value, str) else json.dumps(value, indent=2, ensure_ascii=False)
    print(f"{label}: {text}")
