from app.users.models import User


def test_user_read_list_permissions(client, accounts):
    owner = accounts["owner"]
    assert client.get("/users/me", headers=owner["headers"]).json()["id"] == owner["id"]
    assert client.get("/users/" + str(owner["id"]), headers=owner["headers"]).status_code == 200
    assert (
        client.get("/users/" + str(accounts["other"]["id"]), headers=owner["headers"]).status_code
        == 403
    )
    assert client.get("/users", headers=owner["headers"]).status_code == 403
    assert len(client.get("/users", headers=accounts["admin"]["headers"]).json()) == 4
    assert client.get("/users/999999", headers=accounts["admin"]["headers"]).status_code == 404


def test_user_updates_and_revocation(client, accounts):
    owner = accounts["owner"]
    path = "/users/" + str(owner["id"])
    for values in [{"role": "admin"}, {"is_active": False}]:
        assert client.patch(path, headers=owner["headers"], json=values).status_code == 403
    assert (
        client.patch(
            path, headers=owner["headers"], json={"email": "other@example.com"}
        ).status_code
        == 409
    )
    assert client.patch(path, headers=owner["headers"], json={"email": None}).status_code == 422
    response = client.patch(
        path,
        headers=owner["headers"],
        json={"email": "New@Example.com", "password": "NewPassword123!"},
    )
    assert response.status_code == 200
    assert response.json()["email"] == "new@example.com"
    assert client.get("/users/me", headers=owner["headers"]).status_code == 401
    assert (
        client.post(
            "/auth/refresh", json={"refresh_token": owner["tokens"]["refresh_token"]}
        ).status_code
        == 401
    )
    assert (
        client.post(
            "/auth/login", json={"email": "new@example.com", "password": "NewPassword123!"}
        ).status_code
        == 200
    )


def test_admin_changes_and_self_protection(client, accounts):
    admin = accounts["admin"]
    path = "/users/" + str(accounts["other"]["id"])
    assert (
        client.patch(path, headers=admin["headers"], json={"role": "agent"}).json()["role"]
        == "agent"
    )
    assert client.get("/users/me", headers=accounts["other"]["headers"]).status_code == 401
    assert (
        client.patch(path, headers=admin["headers"], json={"is_active": False}).status_code == 200
    )
    own_path = "/users/" + str(admin["id"])
    assert (
        client.patch(own_path, headers=admin["headers"], json={"role": "client"}).status_code == 403
    )
    assert client.delete(own_path, headers=admin["headers"]).status_code == 403


def test_user_delete_cascades(client, accounts, ticket, database):
    owner = accounts["owner"]
    ticket_id = str(ticket["id"])
    client.post(
        "/tickets/" + ticket_id + "/comments",
        headers=owner["headers"],
        json={"body": "Please help"},
    )
    path = "/users/" + str(owner["id"])
    assert client.delete(path, headers=accounts["other"]["headers"]).status_code == 403
    assert client.delete(path, headers=owner["headers"]).status_code == 204
    assert client.get("/users/me", headers=owner["headers"]).status_code == 401
    assert (
        client.get("/tickets/" + ticket_id, headers=accounts["admin"]["headers"]).status_code == 404
    )
    with database() as db:
        assert db.get(User, owner["id"]) is None
