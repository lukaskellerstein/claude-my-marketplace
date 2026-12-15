import asyncio
import io
import json
import re
from pathlib import Path

import pytest
import yaml
from conftest import PASSWORD, SECRET, Gateway, make_user, settings_for
from fastapi.testclient import TestClient
from sqlalchemy import Column, MetaData, String, Table, insert, select

from common import clock
from common.auth import Principal, make_token
from common.events import MemoryBus, apply_event, publish, relay_once
from identity import cli
from identity.models import Account

ROOT = Path(__file__).resolve().parents[2]
SERVICES = ["identity", "school", "billing", "messages"]


def compose() -> dict:
    return yaml.safe_load((ROOT / "compose.yaml").read_text())


def test_001_a1_compose_declares_every_part_behind_the_gateway():
    """Static check only: that the containers really start needs Docker."""
    services = compose()["services"]
    parts = {"gateway", "web", "nats", *SERVICES, *(f"{s}-db" for s in SERVICES)}
    assert parts <= set(services)
    for name in parts:
        assert "healthcheck" in services[name], name
    assert [n for n, s in services.items() if "ports" in s] == ["gateway"]
    nginx = (ROOT / "gateway" / "nginx.conf").read_text()
    for name in SERVICES:
        assert f"http://{name}:8000/" in nginx


@pytest.mark.parametrize("service", SERVICES)
def test_001_a1_each_service_migrates_and_answers_health(service, tmp_path):
    module = __import__(f"{service}.app", fromlist=["create_app"])
    app = module.create_app(settings_for(service, tmp_path))
    assert TestClient(app).get("/health").json() == {"service": service, "status": "ok"}


def test_001_a2_each_service_reaches_only_its_own_database():
    services = compose()["services"]
    for name in SERVICES:
        env = services[name]["environment"]
        assert f"@{name}-db:5432/{name}" in env["DATABASE_URL"]
        db_net = f"{name}-data"
        members = {n for n, s in services.items() if db_net in s.get("networks", [])}
        # "backup" is not a service: it only copies the databases (017).
        assert members == {name, f"{name}-db", "backup"}
        assert services[f"{name}-db"]["networks"] == [db_net]
    for name in SERVICES:
        for source in (ROOT / "backend" / name).rglob("*.py"):
            for other in set(SERVICES) - {name}:
                found = re.search(rf"^\s*(from|import) {other}\b", source.read_text(), re.M)
                assert not found, f"{source} imports {other}"


def test_001_a3_event_arrives_later_and_is_applied_once(identity_app, tmp_path):
    sender = identity_app.state.sessions
    receiver = settings_for("school", tmp_path)
    from common.db import make_engine, make_sessions

    engine = make_engine(receiver.database_url)
    seen = Table("seen", MetaData(), Column("email", String))
    seen.create(engine)
    target = make_sessions(engine)
    handlers = {"account.created": lambda s, p: s.execute(insert(seen).values(email=p["email"]))}

    async def take(data: bytes) -> None:
        apply_event(target, data, handlers)

    async def scenario() -> None:
        bus = MemoryBus()
        bus.up = False
        make_user(identity_app, "teacher", "t@example.test")
        with pytest.raises(ConnectionError):
            await relay_once(sender, bus)
        bus.up = True
        assert await relay_once(sender, bus) == 1
        assert await relay_once(sender, bus) == 0
        # The receiver was down while the event was sent; it reads it now.
        await bus.consume("school", take)
        bus.redeliver("school")
        await bus.consume("school", take)

    asyncio.run(scenario())
    with target() as session:
        assert session.execute(select(seen.c.email)).scalars().all() == ["t@example.test"]


def test_001_a3_event_of_a_failed_change_is_not_sent(identity_app):
    sessions = identity_app.state.sessions
    with pytest.raises(RuntimeError), sessions.begin() as session:
        publish(session, "account.created", {})
        raise RuntimeError("the change fails")
    assert asyncio.run(relay_once(sessions, MemoryBus())) == 0


@pytest.mark.parametrize("role", ["director", "office", "teacher"])
def test_001_a4_staff_sign_in_with_email_and_password(role, identity_app):
    make_user(identity_app, role, "Someone@Example.test")
    gateway = Gateway(identity_app)
    assert gateway.login("someone@example.test", "wrong password!").status_code == 401
    assert gateway.login("nobody@example.test").status_code == 401
    assert gateway.request("GET", "/me").status_code == 401
    assert gateway.login("SOMEONE@example.test").status_code == 200
    assert gateway.request("GET", "/me").json()["role"] == role
    with identity_app.state.sessions() as session:
        stored = session.scalar(select(Account.password_hash))
    assert stored.startswith("$argon2") and PASSWORD not in stored
    assert gateway.request("POST", "/logout").status_code == 204
    assert gateway.request("GET", "/me").status_code == 401


def test_001_a4_session_ends_after_twelve_hours(signed_in):
    from datetime import timedelta

    gateway = signed_in("office")
    clock.set_now(clock.now() + timedelta(hours=11))
    assert gateway.request("GET", "/me").status_code == 200
    clock.set_now(clock.now() + timedelta(hours=2))
    assert gateway.request("GET", "/me").status_code == 401


@pytest.mark.parametrize("service", SERVICES)
def test_001_a4_every_service_refuses_a_missing_or_forged_token(service, tmp_path):
    module = __import__(f"{service}.app", fromlist=["create_app"])
    client = TestClient(module.create_app(settings_for(service, tmp_path)))
    who = Principal("1", "director", "d@example.test")
    assert client.get("/whoami").status_code == 401
    for bad in (make_token(who, "another-secret-another-secret-12345"),
                make_token(who, SECRET, ttl=-10), "nonsense"):
        assert client.get("/whoami", headers={"X-Auth-Token": bad}).status_code == 401
    good = {"X-Auth-Token": make_token(who, SECRET)}
    assert client.get("/whoami", headers=good).json()["role"] == "director"


def test_001_a5_one_command_makes_the_first_director(identity_app, monkeypatch, capsys):
    monkeypatch.setenv("DATABASE_URL", identity_app.state.settings.database_url)

    def run(email: str) -> int:
        monkeypatch.setattr("sys.stdin", io.StringIO(PASSWORD + "\n"))
        return cli.main(
            ["create-director", "--email", email, "--name", "Dana", "--password-stdin"]
        )

    assert run("dana@example.test") == 0
    assert Gateway(identity_app).login("dana@example.test").json()["role"] == "director"
    assert run("second@example.test") == 1
    assert "already exists" in capsys.readouterr().err
    assert Gateway(identity_app).login("second@example.test").status_code == 401


ALLOWED = {("director", "office"), ("office", "teacher")}


@pytest.mark.parametrize("maker", ["director", "office", "teacher", "parent", None])
@pytest.mark.parametrize("target", ["director", "office", "teacher", "parent"])
def test_001_a6_only_director_makes_office_and_office_makes_teachers(
    maker, target, identity_app, signed_in
):
    if maker == "parent":  # Parents have no password; give the gateway a parent token.
        token = make_token(Principal("p", "parent", "p@example.test"), SECRET)
        client = TestClient(identity_app)
        send = lambda body: client.post("/accounts", json=body, headers={"X-Auth-Token": token})  # noqa: E731
    else:
        gateway = signed_in(maker) if maker else Gateway(identity_app)
        send = lambda body: gateway.request("POST", "/accounts", json=body)  # noqa: E731
    response = send(
        {"email": "new@example.test", "name": "New", "role": target, "password": PASSWORD}
    )
    if (maker, target) in ALLOWED:
        assert response.status_code == 201
    else:
        assert response.status_code == (401 if maker is None else 403)


def test_001_a6_disabling_an_account_ends_its_sessions_and_is_announced(identity_app, signed_in):
    office = signed_in("office")
    teacher = signed_in("teacher")
    listed = office.request("GET", "/accounts").json()
    assert [a["role"] for a in listed] == ["teacher"]
    path = f"/accounts/{listed[0]['id']}"
    assert teacher.request("PATCH", path, json={"active": False}).status_code == 403
    assert office.request("PATCH", path, json={"active": False}).status_code == 200
    assert teacher.request("GET", "/me").status_code == 401
    assert teacher.login("teacher@example.test").status_code == 401
    bus = MemoryBus()
    asyncio.run(relay_once(identity_app.state.sessions, bus))
    last = json.loads(bus.log[-1][1])
    assert last["type"] == "account.changed" and last["payload"]["active"] is False
    assert "password" not in json.dumps(last)
