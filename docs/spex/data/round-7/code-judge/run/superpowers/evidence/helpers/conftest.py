"""Tests run against a real PostgreSQL: one database per service, emptied per test."""
import os

import psycopg
import pytest

PG = os.environ.get("TEST_PG", "postgres:test@127.0.0.1:55432")


@pytest.fixture(scope="session")
def pg_url():
    made = {}

    def url(name):
        if name not in made:
            with psycopg.connect(f"postgresql://{PG}/postgres", autocommit=True) as c:
                c.execute(f'DROP DATABASE IF EXISTS "test_{name}" WITH (FORCE)')
                c.execute(f'CREATE DATABASE "test_{name}"')
            made[name] = f"postgresql+psycopg://{PG}/test_{name}"
        return made[name]

    return url


@pytest.fixture
def school_db(pg_url):
    from st_common import clock
    from st_common.db import Database
    from st_school import models

    yield Database.fresh(pg_url("school"), models.Base)
    clock.freeze(None)


@pytest.fixture
def school(school_db):
    with school_db.session() as s:
        yield s
