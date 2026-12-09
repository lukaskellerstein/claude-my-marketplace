"""All four services in one process, over one bus in memory."""

import asyncio
import json
from pathlib import Path
from typing import Any

from fastapi.testclient import TestClient

from common import clock
from common.auth import HEADER, Principal, make_token
from common.events import MemoryBus, apply_event, relay_once
from common.migrate import migrate
from common.service import run_jobs
from common.settings import Settings

SECRET = "test-secret-test-secret-test-secret-1234"
SERVICES = ["identity", "school", "billing", "messages"]


class Client:
    """Calls one service as one person, as the gateway would."""

    def __init__(self, app, principal: Principal | None) -> None:
        self.http = TestClient(app)
        self.principal = principal

    def call(self, method: str, path: str, expect: int | None = None, **kwargs: Any):
        headers = {}
        if self.principal:
            headers[HEADER] = make_token(self.principal, SECRET)
        response = self.http.request(method, path, headers=headers, **kwargs)
        if expect is None:
            assert response.status_code < 300, (path, response.status_code, response.text)
        else:
            assert response.status_code == expect, (path, response.status_code, response.text)
        if response.headers.get("content-type", "").startswith("application/json"):
            return response.json()
        return response

    def get(self, path: str, **kw: Any):
        return self.call("GET", path, **kw)

    def post(self, path: str, body: Any = None, **kw: Any):
        return self.call("POST", path, json=body, **kw)

    def put(self, path: str, body: Any = None, **kw: Any):
        return self.call("PUT", path, json=body, **kw)

    def delete(self, path: str, **kw: Any):
        return self.call("DELETE", path, **kw)


class World:
    def __init__(self, tmp_path: Path) -> None:
        self.bus = MemoryBus()
        self.outbox = tmp_path / "outbox"
        self.apps = {}
        for name in SERVICES:
            url = f"sqlite:///{tmp_path / name}.db"
            migrate(name, url)
            settings = Settings(name, url, SECRET, outbox_dir=str(self.outbox))
            module = __import__(f"{name}.app", fromlist=["create_app"])
            self.apps[name] = module.create_app(settings)

    def flush(self) -> None:
        """Deliver every event, also the ones that receiving makes."""

        async def run() -> None:
            while True:
                moved = 0
                for app in self.apps.values():
                    moved += await relay_once(app.state.sessions, self.bus)
                for name, app in self.apps.items():

                    async def receive(data: bytes, app=app) -> None:
                        apply_event(app.state.sessions, data, app.state.handlers)

                    await self.bus.consume(name, receive)
                if not moved:
                    return

        asyncio.run(run())

    def jobs(self) -> None:
        self.flush()
        for app in self.apps.values():
            run_jobs(app.state.sessions, app.state.jobs)
        self.flush()

    def at(self, moment: str) -> None:
        """Set the current time, Prague: "2026-09-01T10:00"."""
        from datetime import datetime

        clock.set_now(datetime.fromisoformat(moment))

    def client(self, service: str, role: str | None, user_id: str = "") -> Client:
        principal = None
        if role:
            user_id = user_id or f"{role}-1"
            principal = Principal(user_id, role, f"{user_id}@example.test")
        return Client(self.apps[service], principal)

    def events(self, type_: str) -> list[dict[str, Any]]:
        found = [json.loads(data) for _, data in self.bus.log]
        return [e["payload"] for e in found if e["type"] == type_]

    def mail(self, to: str | None = None) -> list[str]:
        from email import policy
        from email.parser import BytesParser

        texts = []
        for path in sorted((self.outbox / "email").glob("*.eml")):
            message = BytesParser(policy=policy.default).parsebytes(path.read_bytes())
            if to is None or message["To"] == to:
                body = message.get_body(("plain",))
                texts.append(f"{message['To']}\n{message['Subject']}\n{body.get_content()}")
        return texts

    def sms(self) -> list[str]:
        return [p.read_text() for p in sorted((self.outbox / "sms").glob("*.txt"))]
