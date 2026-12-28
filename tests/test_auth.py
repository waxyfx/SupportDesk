from datetime import timedelta

import jwt
import pytest
from sqlalchemy import select

from app.auth.models import AuthSession
from app.auth.security import hash_refresh_token, verify_password
from app.config import settings
from app.time import utc_now
from app.users.models import User


def test_register_hash_and_duplicate(client, database):
    data = {"email": "Person@EXAMPLE.COM", "password": "PassWord123!"}
    response = client.post("/auth/register", json=data)
    assert response.status_code == 201
    assert response.json()["role"] == "client"
    assert response.json()["email"] == "person@example.com"
    assert "hashed_password" not in response.json()
    with database() as db:
        user = db.get(User, response.json()["id"])
        assert user.hashed_password.startswith("$argon2id$")
        assert verify_password(data["password"], user.hashed_password)
    assert client.post("/users/register", json=data).status_code == 409


@pytest.mark.parametrize(
    "data",
    [
        {"email": "bad", "password": "password123"},
        {"email": "a@example.com", "password": "short"},
        {"email": "a@example.com", "password": "password123", "role": "admin"},
        {"email": "a@example.com", "password": "password123", "is_active": False},
    ],
)
def test_registration_validation(client, data):
    assert client.post("/auth/register", json=data).status_code == 422


def test_login_invalid_and_inactive(client, accounts, database):
    for email in ["owner@example.com", "missing@example.com"]:
        response = client.post("/auth/login", json={"email": email, "password": "wrong"})
        assert response.status_code == 401
        assert response.headers["www-authenticate"] == "Bearer"
    with database() as db:
        db.get(User, accounts["owner"]["id"]).is_active = False
        db.commit()
    assert (
        client.post(
            "/auth/login", json={"email": "owner@example.com", "password": "SafePassword123!"}
        ).status_code
        == 401
    )
    assert client.get("/users/me", headers=accounts["owner"]["headers"]).status_code == 401


def test_refresh_rotation_and_logout(client, accounts, database):
    old = accounts["owner"]["tokens"]
    with database() as db:
        session = db.scalar(
            select(AuthSession).where(AuthSession.user_id == accounts["owner"]["id"])
        )
        assert session.refresh_token_hash == hash_refresh_token(old["refresh_token"])
        assert session.refresh_token_hash != old["refresh_token"]
    response = client.post("/auth/refresh", json={"refresh_token": old["refresh_token"]})
    assert response.status_code == 200
    assert response.headers["cache-control"] == "no-store"
    new = response.json()
    assert new["refresh_token"] != old["refresh_token"]
    assert (
        client.post("/auth/refresh", json={"refresh_token": old["refresh_token"]}).status_code
        == 401
    )
    headers = {"Authorization": "Bearer " + new["access_token"]}
    assert client.get("/users/me", headers=headers).status_code == 200
    assert client.post("/auth/logout", headers=headers).status_code == 204
    assert client.get("/users/me", headers=headers).status_code == 401
    assert client.get("/users/me", headers=accounts["owner"]["headers"]).status_code == 401
    assert (
        client.post("/auth/refresh", json={"refresh_token": new["refresh_token"]}).status_code
        == 401
    )


def test_expired_session(client, accounts, database):
    with database() as db:
        session = db.scalar(
            select(AuthSession).where(AuthSession.user_id == accounts["owner"]["id"])
        )
        session.expires_at = utc_now() - timedelta(seconds=1)
        db.commit()
    assert client.get("/users/me", headers=accounts["owner"]["headers"]).status_code == 401
    assert (
        client.post(
            "/auth/refresh", json={"refresh_token": accounts["owner"]["tokens"]["refresh_token"]}
        ).status_code
        == 401
    )


@pytest.mark.parametrize(
    "change",
    ["expired", "issuer", "audience", "type", "missing", "signature", "subject", "algorithm"],
)
def test_invalid_jwt(client, accounts, change):
    token = accounts["owner"]["tokens"]["access_token"]
    payload = jwt.decode(token, options={"verify_signature": False})
    secret = settings.jwt_secret
    algorithm = "HS256"
    if change == "expired":
        payload["exp"] = utc_now() - timedelta(seconds=1)
    elif change == "issuer":
        payload["iss"] = "other"
    elif change == "audience":
        payload["aud"] = "other"
    elif change == "type":
        payload["type"] = "refresh"
    elif change == "missing":
        del payload["exp"]
    elif change == "signature":
        secret = "different-secret-value-at-least-32-bytes"
    elif change == "subject":
        payload["sub"] = "invalid"
    elif change == "algorithm":
        algorithm = "HS384"
        secret = secret + "padding-for-the-alternative-algorithm"
    invalid = jwt.encode(payload, secret, algorithm=algorithm)
    assert (
        client.get("/users/me", headers={"Authorization": "Bearer " + invalid}).status_code == 401
    )


@pytest.mark.parametrize("header", [None, "Bearer garbage", "Basic abc"])
def test_missing_or_malformed_credentials(client, header):
    headers = {}
    if header:
        headers["Authorization"] = header
    assert client.get("/tickets", headers=headers).status_code == 401


def test_logout_only_revokes_current_session(client, accounts):
    second = client.post(
        "/auth/login", json={"email": "owner@example.com", "password": "SafePassword123!"}
    ).json()
    assert client.post("/auth/logout", headers=accounts["owner"]["headers"]).status_code == 204
    headers = {"Authorization": "Bearer " + second["access_token"]}
    assert client.get("/users/me", headers=headers).status_code == 200
    assert (
        client.post("/auth/refresh", json={"refresh_token": second["refresh_token"]}).status_code
        == 200
    )


def test_unknown_refresh_and_alias_registration(client):
    assert client.post("/auth/refresh", json={"refresh_token": "x" * 64}).status_code == 401
    assert client.post("/auth/refresh", json={"refresh_token": "short"}).status_code == 422
    response = client.post(
        "/users/register", json={"email": "alias@example.com", "password": "PassWord123!"}
    )
    assert response.status_code == 201
