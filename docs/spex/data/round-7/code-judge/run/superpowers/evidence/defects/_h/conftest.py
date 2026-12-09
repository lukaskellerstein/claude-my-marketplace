import sys, psycopg, pytest
sys.path.insert(0, "/Users/lukaskellerstein/.cache/spex-bench/round-7/judge/superpowers/clean/backend/tests")
PG = "postgres:test@127.0.0.1:56532"
@pytest.fixture
def school(request):
    from st_common import clock
    from st_common.db import Database
    from st_school import models
    name = "cjrepro_s2"
    with psycopg.connect(f"postgresql://{PG}/postgres", autocommit=True) as c:
        c.execute(f'DROP DATABASE IF EXISTS "{name}" WITH (FORCE)')
        c.execute(f'CREATE DATABASE "{name}"')
    db = Database.fresh(f"postgresql+psycopg://{PG}/{name}", models.Base)
    with db.session() as s:
        yield s
    clock.freeze(None)
