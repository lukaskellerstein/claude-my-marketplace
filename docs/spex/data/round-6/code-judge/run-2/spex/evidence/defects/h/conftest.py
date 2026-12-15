"""Service tests: the real apps and migrations, on SQLite files, without NATS."""

import importlib

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from songthrush.common import clock, events, migrations
from songthrush.common.config import Settings
from songthrush.common.models import OutboxEvent
from songthrush.identity import accounts

PASSWORD = "correct-horse-battery"


class World:
    def __init__(self, tmp_path):
        self.tmp_path = tmp_path
        self.outbox = tmp_path / "outbox"
        self.apps = {}

    def app(self, service):
        if service not in self.apps:
            settings = Settings(
                database_url=f"sqlite:///{self.tmp_path / service}.db",
                session_secret="test-secret",
                public_url="http://school.test",
                outbox_dir=str(self.outbox),
            )
            migrations.upgrade(service, settings.database_url)
            module = importlib.import_module(f"songthrush.{service}.main")
            self.apps[service] = module.build(settings)
        return self.apps[service]

    def client(self, service="identity"):
        return TestClient(self.app(service))

    def db(self, service="identity"):
        return self.app(service).state.sessions.begin()

    def deliver(self, *targets, source="identity"):
        """Carry one service's saved events to the subscribers, as the bus does."""
        with self.db(source) as db:
            pending = list(db.scalars(select(OutboxEvent).order_by(OutboxEvent.created_at)))
            for event in pending:
                db.delete(event)
        for event in pending:
            for target in targets:
                app = self.app(target)
                handler = app.state.subscriptions.get(event.subject)
                if handler:
                    events.handle_once(app.state.sessions, target, event.id, event.payload, handler)
        return pending

    def director(self):
        with self.db() as db:
            accounts.set_up_director(db, "reditel@example.com", "Ředitel", PASSWORD)
        return self.login("reditel@example.com")

    def parent(self, email="rodic@example.com"):
        with self.db() as db:
            accounts.create_parent(db, email, "Jana Nováková")

    def login(self, email, password=PASSWORD):
        client = self.client()
        response = client.post("/api/identity/login", json={"email": email, "password": password})
        assert response.status_code == 200, response.text
        return client

    def staff(self, by, role, email):
        response = by.post(
            "/api/identity/staff",
            json={"email": email, "name": email, "role": role, "password": PASSWORD},
        )
        assert response.status_code == 201, response.text
        return response.json()


@pytest.fixture
def world(tmp_path):
    return World(tmp_path)


@pytest.fixture
def later(monkeypatch):
    """Move the clock forward by the given number of seconds."""
    real = clock.now

    def move(seconds):
        monkeypatch.setattr(clock, "now", lambda: real() + seconds)

    return move
