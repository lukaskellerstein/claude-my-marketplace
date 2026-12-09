import re
from datetime import timedelta

from fastapi.testclient import TestClient

from common import clock
from common.events import publish
from identity.models import Account


def parent(world, email="mama@example.test", language="cs") -> None:
    with world.apps["identity"].state.sessions.begin() as session:
        session.add(Account(email=email, name="Mama", role="parent", language=language))


def ask(world, email) -> dict:
    return world.client("identity", None).post("/parent/link", {"email": email}, expect=202)


def token_from(text: str) -> str:
    return re.search(r"/parent/enter#(\S+)", text).group(1)


def request_message(world, type_, payload) -> None:
    with world.apps["identity"].state.sessions.begin() as session:
        publish(session, type_, payload)
    world.flush()


def test_002_a1_an_email_is_one_file_and_a_repeat_adds_none(world):
    request_message(
        world,
        "email.requested",
        {"to": "a@example.test", "language": "cs", "template": "sign_in",
         "params": {"link": "L"}, "attachments": [{"name": "f.pdf", "content": "UERG"}]},
    )
    world.bus.redeliver("messages")
    world.flush()
    files = list((world.outbox / "email").glob("*"))
    assert len(files) == 1
    text = files[0].read_text()
    assert "To: a@example.test" in text and "Subject: " in text
    assert "přihlaste" in text and 'filename="f.pdf"' in text


def test_002_a2_a_text_message_is_one_file(world):
    request_message(
        world,
        "sms.requested",
        {"phone": "+420123456789", "language": "en", "template": "sign_in",
         "params": {"link": "L"}},
    )
    assert len(world.sms()) == 1
    assert "+420123456789" in world.sms()[0] and "sign in" in world.sms()[0]


def test_002_a3_a_link_signs_in_once_and_expires(world):
    parent(world)
    world.at("2026-09-01T10:00")
    ask(world, "MAMA@example.test")
    world.flush()
    token = token_from(world.mail("mama@example.test")[0])
    browser = TestClient(world.apps["identity"])
    assert browser.post("/parent/enter", json={"token": token}).json()["role"] == "parent"
    assert browser.get("/internal/verify").headers["X-Auth-Token"]
    assert browser.post("/parent/enter", json={"token": token}).status_code == 401

    ask(world, "mama@example.test")
    world.flush()
    late = [token_from(m) for m in world.mail() if token_from(m) != token][0]
    clock.set_now(clock.now() + timedelta(minutes=31))
    assert browser.post("/parent/enter", json={"token": late}).status_code == 401


def test_002_a4_unknown_and_staff_addresses_get_the_same_answer_and_no_link(world):
    parent(world)
    with world.apps["identity"].state.sessions.begin() as session:
        session.add(Account(email="staff@example.test", name="S", role="office"))
    known = ask(world, "mama@example.test")
    assert ask(world, "nobody@example.test") == known == ask(world, "staff@example.test")
    world.flush()
    assert len(world.mail()) == 1


def test_002_a5_a_message_is_in_the_familys_language(world):
    parent(world, "cz@example.test", "cs")
    parent(world, "en@example.test", "en")
    ask(world, "cz@example.test")
    ask(world, "en@example.test")
    world.flush()
    assert "Přihlášení do Songthrush" in world.mail("cz@example.test")[0]
    assert "Sign in to Songthrush" in world.mail("en@example.test")[0]
