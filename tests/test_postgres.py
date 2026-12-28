import os
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from uuid import uuid4

import pytest
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.engine import make_url

from alembic import command
from app.main import app

pytestmark = pytest.mark.skipif(
    not os.getenv("TEST_DATABASE_URL"), reason="Requires PostgreSQL TEST_DATABASE_URL"
)


@pytest.fixture
def migration_connection():
    url = os.environ["TEST_DATABASE_URL"]
    admin_engine = create_engine(url)
    schema = "migration_" + uuid4().hex
    with admin_engine.begin() as connection:
        connection.execute(text("CREATE SCHEMA " + schema))
    scoped_url = make_url(url).update_query_dict({"options": "-csearch_path=" + schema})
    engine = create_engine(scoped_url)
    with engine.connect() as connection:
        yield connection
    engine.dispose()
    with admin_engine.begin() as connection:
        connection.execute(text("DROP SCHEMA " + schema + " CASCADE"))
    admin_engine.dispose()


def test_migration_roundtrip_with_existing_data(migration_connection):
    connection = migration_connection
    config = Config("alembic.ini")
    config.attributes["connection"] = connection
    command.upgrade(config, "8038282fdd50")
    connection.execute(
        text(
            "INSERT INTO users (id, email, password, is_active, created_at) VALUES (1, 'Old@Example.com', 'old-hash-preserved', true, now())"
        )
    )
    connection.execute(
        text(
            "INSERT INTO tickets (id, title, description, status, owner_id, created_at, updated_at) VALUES (1, 'Old ticket', 'Keep this content', 'open', 1, now(), now())"
        )
    )
    connection.commit()
    command.upgrade(config, "head")
    assert (
        connection.execute(text("SELECT priority FROM tickets WHERE id=1")).scalar_one() == "medium"
    )
    assert (
        connection.execute(text("SELECT hashed_password FROM users WHERE id=1")).scalar_one()
        == "old-hash-preserved"
    )
    assert (
        connection.execute(text("SELECT email FROM users WHERE id=1")).scalar_one()
        == "old@example.com"
    )
    command.check(config)
    connection.commit()
    command.downgrade(config, "base")
    assert inspect(connection).get_table_names() == ["alembic_version"]
    connection.commit()
    command.upgrade(config, "head")
    command.check(config)
    assert "auth_sessions" in inspect(connection).get_table_names()


def test_simultaneous_refresh_only_one_succeeds(client, accounts):
    refresh_token = accounts["owner"]["tokens"]["refresh_token"]
    barrier = Barrier(2)

    def refresh():
        with TestClient(app) as concurrent_client:
            barrier.wait(timeout=10)
            return concurrent_client.post(
                "/auth/refresh", json={"refresh_token": refresh_token}
            ).status_code

    with ThreadPoolExecutor(max_workers=2) as pool:
        first = pool.submit(refresh)
        second = pool.submit(refresh)
        statuses = sorted([first.result(timeout=20), second.result(timeout=20)])
    assert statuses == [200, 401]


def test_simultaneous_registration_has_conflict(client):
    barrier = Barrier(2)

    def register():
        with TestClient(app) as concurrent_client:
            barrier.wait(timeout=10)
            return concurrent_client.post(
                "/auth/register", json={"email": "race@example.com", "password": "SafePassword123!"}
            ).status_code

    with ThreadPoolExecutor(max_workers=2) as pool:
        first = pool.submit(register)
        second = pool.submit(register)
        statuses = sorted([first.result(timeout=20), second.result(timeout=20)])
    assert statuses == [201, 409]
