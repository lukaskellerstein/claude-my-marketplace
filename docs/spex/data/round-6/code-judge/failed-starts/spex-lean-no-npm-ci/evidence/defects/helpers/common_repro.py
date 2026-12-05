"""Shared setup: the tree's own test world (4 services, SQLite, in-memory bus). Temp data only."""
import asyncio, sys, tempfile, traceback
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[3] / "clean" / "backend"
sys.path[:0] = [str(BACKEND), str(BACKEND / "tests")]

from billed import Billed  # noqa: E402
from common import clock  # noqa: E402
from common.events import apply_event, relay_once  # noqa: E402
from world import World  # noqa: E402


def setup(at="2026-08-20T10:00"):
    world = World(Path(tempfile.mkdtemp(prefix="cj-repro-")))
    world.at(at)
    school = Billed(world).build()
    return world, school


def pump(world, rounds=1):
    """Like world.flush, but a failing consumer stays on its event (as with nak) and the rest go on."""
    errors = []

    async def run():
        for _ in range(rounds):
            for app in world.apps.values():
                await relay_once(app.state.sessions, world.bus)
            for name, app in world.apps.items():
                async def receive(data, app=app):
                    apply_event(app.state.sessions, data, app.state.handlers)
                try:
                    await world.bus.consume(name, receive)
                except Exception as e:
                    errors.append((name, f"{type(e).__name__}: {e}"))

    asyncio.run(run())
    return errors


def stuck_on(world, name):
    import json
    i = world.bus._cursor.get(name, 0)
    if i >= len(world.bus.log):
        return f"{name}: nothing waiting"
    return (f"{name}: stuck on {json.loads(world.bus.log[i][1])['type']!r}, "
            f"{len(world.bus.log) - i} events waiting")
