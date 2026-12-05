import sys
R = "/Users/lukaskellerstein/Projects/Github/lukaskellerstein/claude-my-marketplace/docs/spex/data/round-6/code-judge/run/superpowers/clean/backend"
sys.path[:0] = [R, R + "/tests"]
from fastapi.testclient import TestClient
from sqlalchemy import select
from st_common import clock, events
from st_common.db import Database

PG = "postgresql+psycopg://postgres:test@127.0.0.1:55491/test_"


def db(name, models):
    return Database.fresh(PG + name, models.Base)


def call(c, method, url, **kw):
    r = c.request(method, url, **kw)
    print(f"{method} {url} {kw.get('json', '') if len(str(kw.get('json', ''))) < 300 else '...'} -> {r.status_code}"
          + (f" {r.text}" if r.status_code != 200 else ""))
    assert r.status_code == 200
    return r.json()


def office(school_db):
    from st_school import main
    return TestClient(main.create(school_db), headers={"x-user-id": "o", "x-role": "office"})
