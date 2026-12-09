import pytest
from alembic.autogenerate import compare_metadata
from alembic.runtime.migration import MigrationContext
from world import SERVICES

from common.db import make_engine
from common.makemigration import models_of
from common.migrate import migrate


@pytest.mark.parametrize("service", SERVICES)
def test_migrations_match_the_models(service, tmp_path):
    url = f"sqlite:///{tmp_path}/db"
    migrate(service, url)
    with make_engine(url).connect() as connection:
        differences = compare_metadata(MigrationContext.configure(connection), models_of(service))
    assert differences == []
