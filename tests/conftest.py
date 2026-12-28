import os
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

os.environ["JWT_SECRET"] = "test-only-secret-value-with-at-least-32-bytes"

from app.database import Base, get_db
from app.main import app
from app.users.models import User


@pytest.fixture
def database():
    database_url = os.getenv("TEST_DATABASE_URL")
    schema = None
    if database_url:
        engine = create_engine(database_url)
        schema = "test_" + uuid4().hex
        with engine.begin() as connection:
            connection.execute(text("CREATE SCHEMA " + schema))
        engine = engine.execution_options(schema_translate_map={None: schema})
    else:
        engine = create_engine(
            "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
        )

        @event.listens_for(engine, "connect")
        def enable_foreign_keys(connection, record):
            connection.execute("PRAGMA foreign_keys=ON")

    Base.metadata.create_all(engine)
    sessions = sessionmaker(bind=engine, autoflush=False)
    yield sessions
    if schema:
        with engine.begin() as connection:
            connection.execute(text("DROP SCHEMA " + schema + " CASCADE"))
    else:
        Base.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture
def client(database):
    def override_db():
        with database() as db:
            try:
                yield db
            except Exception:
                db.rollback()
                raise

    app.dependency_overrides[get_db] = override_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def accounts(client, database):
    result = {}
    for name in ["owner", "other", "agent", "admin"]:
        email = name + "@example.com"
        response = client.post(
            "/auth/register", json={"email": email, "password": "SafePassword123!"}
        )
        assert response.status_code == 201
        user_id = response.json()["id"]
        if name in ["agent", "admin"]:
            with database() as db:
                db.get(User, user_id).role = name
                db.commit()
        response = client.post("/auth/login", json={"email": email, "password": "SafePassword123!"})
        assert response.status_code == 200
        result[name] = {
            "id": user_id,
            "headers": {"Authorization": "Bearer " + response.json()["access_token"]},
            "tokens": response.json(),
        }
    return result


@pytest.fixture
def ticket(client, accounts):
    response = client.post(
        "/tickets",
        headers=accounts["owner"]["headers"],
        json={"title": "Cannot log in", "description": "Account is locked", "priority": "high"},
    )
    assert response.status_code == 201
    return response.json()
