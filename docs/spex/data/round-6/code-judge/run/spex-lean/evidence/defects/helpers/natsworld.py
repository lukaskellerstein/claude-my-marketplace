"""World, but over the product's real NatsBus and a real JetStream (own container, port 14222)."""
import asyncio, logging, threading, time
from harness import *
from sqlalchemy import select, func
from common import events

URL = "nats://127.0.0.1:14222"
FAILED = []

class Count(logging.Handler):
    def emit(self, record):
        if "event failed" in record.getMessage():
            FAILED.append((time.strftime("%H:%M:%S"), f"{record.exc_info[0].__name__}: {record.exc_info[1]}"))

logging.getLogger("events").addHandler(Count()); logging.getLogger("events").propagate = False

class NatsWorld(World):
    def __init__(self, tmp):
        super().__init__(tmp)
        self.loop = asyncio.new_event_loop()
        threading.Thread(target=self.loop.run_forever, daemon=True).start()
        self.mon = events.NatsBus(URL)
        self.run(self.mon._connect())
        for name, app in self.apps.items():
            bus = events.NatsBus(URL)
            asyncio.run_coroutine_threadsafe(events.run_relay(app.state.sessions, bus, 0.1), self.loop)
            asyncio.run_coroutine_threadsafe(
                events.run_consumer(app.state.sessions, bus, name, app.state.handlers), self.loop)
        time.sleep(1)

    def run(self, coro):
        return asyncio.run_coroutine_threadsafe(coro, self.loop).result(30)

    def consumer(self, name):
        i = self.run(self.mon._js.consumer_info("EVENTS", name))
        return {"waiting_not_delivered": i.num_pending, "unacked": i.num_ack_pending,
                "redelivered": i.num_redelivered, "max_ack_pending": i.config.max_ack_pending}

    def unsent(self):
        n = 0
        for app in self.apps.values():
            with app.state.sessions() as s:
                n += s.scalar(select(func.count()).select_from(events.outbox)
                              .where(events.outbox.c.sent_at.is_(None)))
        return n

    def flush(self, limit=15):
        end, quiet = time.time() + limit, 0
        while time.time() < end and quiet < 3:
            time.sleep(0.4)
            try:
                done = not self.unsent() and all(
                    self.consumer(n)["waiting_not_delivered"] + self.consumer(n)["unacked"] == 0
                    for n in self.apps)
            except Exception:
                done = False
            quiet = quiet + 1 if done else 0
