import pytest
from sqlalchemy.exc import OperationalError

from app.database import get_db
from app.main import app


def test_health_openapi_and_cors(client):
    assert client.get("/").status_code == 200
    assert client.get("/health").json() == {"status": "healthy"}
    assert client.get("/docs").status_code == 200
    assert "/auth/refresh" in client.get("/openapi.json").json()["paths"]
    response = client.options(
        "/tickets",
        headers={
            "Origin": "http://localhost:5500",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "authorization,content-type",
        },
    )
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:5500"
    response = client.options(
        "/tickets",
        headers={"Origin": "https://untrusted.example", "Access-Control-Request-Method": "POST"},
    )
    assert response.status_code == 400


@pytest.mark.parametrize(
    "method,path,body",
    [
        ("get", "/users", None),
        ("get", "/users/me", None),
        ("get", "/users/1", None),
        ("patch", "/users/1", {"email": "new@example.com"}),
        ("delete", "/users/1", None),
        ("get", "/tickets", None),
        ("post", "/tickets", {"title": "A", "description": "B"}),
        ("get", "/tickets/1", None),
        ("patch", "/tickets/1", {"title": "B"}),
        ("delete", "/tickets/1", None),
        ("patch", "/tickets/1/status", {"status": "closed"}),
        ("patch", "/tickets/1/assignee", {"assignee_id": None}),
        ("get", "/tickets/1/history", None),
        ("get", "/tickets/1/comments", None),
        ("post", "/tickets/1/comments", {"body": "A"}),
        ("get", "/comments/1", None),
        ("patch", "/comments/1", {"body": "A"}),
        ("delete", "/comments/1", None),
        ("post", "/auth/logout", None),
    ],
)
def test_all_private_endpoints_require_login(client, method, path, body):
    assert client.request(method, path, json=body).status_code == 401


def test_database_error_does_not_leak_details(client):
    original = app.dependency_overrides[get_db]

    def unavailable():
        raise OperationalError("secret query", {}, Exception("secret password"))

    app.dependency_overrides[get_db] = unavailable
    try:
        response = client.get("/health")
        assert response.status_code == 503
        assert "secret" not in response.text
    finally:
        app.dependency_overrides[get_db] = original
