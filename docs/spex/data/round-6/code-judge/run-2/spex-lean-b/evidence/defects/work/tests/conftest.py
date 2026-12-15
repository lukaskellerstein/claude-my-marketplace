from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from world import World

from common import clock
from common.migrate import migrate
from common.settings import Settings
from identity import accounts
from identity.app import create_app

SECRET = "test-secret-test-secret-test-secret-1234"
PASSWORD = "correct horse battery"


@pytest.fixture(autouse=True)
def real_time():
    yield
    clock.set_now(None)


def settings_for(service: str, tmp_path: Path) -> Settings:
    url = f"sqlite:///{tmp_path / service}.db"
    migrate(service, url)
    return Settings(service=service, database_url=url, internal_secret=SECRET)


@pytest.fixture
def identity_app(tmp_path):
    return create_app(settings_for("identity", tmp_path))


def make_user(app, role: str, email: str) -> None:
    with app.state.sessions.begin() as session:
        accounts.create_account(session, email, role.title(), role, PASSWORD)


class Gateway:
    """A browser behind the gateway: the cookie is turned into the token header."""

    def __init__(self, app) -> None:
        self.client = TestClient(app)

    def login(self, email: str, password: str = PASSWORD):
        return self.client.post("/login", json={"email": email, "password": password})

    def request(self, method: str, path: str, **kwargs):
        token = self.client.get("/internal/verify").headers.get("X-Auth-Token")
        headers = {"X-Auth-Token": token} if token else {}
        return self.client.request(method, path, headers=headers, **kwargs)


@pytest.fixture
def signed_in(identity_app):
    def factory(role: str) -> Gateway:
        email = f"{role}@example.test"
        make_user(identity_app, role, email)
        gateway = Gateway(identity_app)
        assert gateway.login(email).status_code == 200
        return gateway

    return factory


@pytest.fixture
def world(tmp_path):
    return World(tmp_path)
