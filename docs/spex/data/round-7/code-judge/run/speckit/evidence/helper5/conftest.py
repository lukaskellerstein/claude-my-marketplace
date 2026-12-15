import pytest
from fastapi.testclient import TestClient

from app.db.models import Base
from app.domain import journal
from app.main import build
from common import testing
from common.config import load_settings


@pytest.fixture(scope="session")
def database():
    return testing.fresh_database("school", migrations="migrations")


@pytest.fixture
def db(database):
    testing.reset(database, Base.metadata)
    return database


@pytest.fixture
def app(db):
    return build(load_settings("school"), db, start_bus=False, public_key=testing.KEY.public_key())


@pytest.fixture
def client(app):
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def office():
    return testing.headers("office")


@pytest.fixture(autouse=True)
def journal_dir(tmp_path, monkeypatch):
    monkeypatch.setattr(journal, "DIRECTORY", str(tmp_path))
    return tmp_path
