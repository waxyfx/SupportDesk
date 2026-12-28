import pytest
from sqlalchemy import func, select

from app.comments.models import Comment
from app.history.models import TicketHistory


def test_ticket_crud_and_history(client, accounts, ticket, database):
    headers = accounts["owner"]["headers"]
    path = "/tickets/" + str(ticket["id"])
    assert ticket["owner_id"] == accounts["owner"]["id"]
    assert ticket["priority"] == "high"
    assert client.get(path, headers=headers).status_code == 200
    response = client.patch(
        path, headers=headers, json={"title": " Updated title ", "priority": "urgent"}
    )
    assert response.status_code == 200
    assert response.json()["title"] == "Updated title"
    history = client.get(path + "/history", headers=headers).json()
    assert len(history) == 3
    assert history[2]["field"] == "priority"
    assert history[2]["old_value"] == "high"
    assert history[2]["new_value"] == "urgent"
    client.patch(path, headers=headers, json={"priority": "urgent"})
    assert len(client.get(path + "/history", headers=headers).json()) == 3
    client.post(path + "/comments", headers=headers, json={"body": "Help"})
    assert client.delete(path, headers=headers).status_code == 204
    assert client.get(path, headers=headers).status_code == 404
    with database() as db:
        assert db.scalar(select(func.count()).select_from(Comment)) == 0
        assert db.scalar(select(func.count()).select_from(TicketHistory)) == 0


def test_ticket_visibility_and_assignment(client, accounts, ticket):
    path = "/tickets/" + str(ticket["id"])
    for name in ["other", "agent"]:
        headers = accounts[name]["headers"]
        assert client.get(path, headers=headers).status_code == 404
        assert client.patch(path, headers=headers, json={"title": "No"}).status_code == 404
        assert client.delete(path, headers=headers).status_code == 404
        assert client.get(path + "/history", headers=headers).status_code == 404
        assert (
            client.get("/tickets?owner_id=" + str(accounts["owner"]["id"]), headers=headers).json()
            == []
        )
    assert (
        client.patch(
            path + "/assignee",
            headers=accounts["owner"]["headers"],
            json={"assignee_id": accounts["agent"]["id"]},
        ).status_code
        == 403
    )
    admin = accounts["admin"]["headers"]
    assert (
        client.patch(
            path + "/assignee", headers=admin, json={"assignee_id": accounts["other"]["id"]}
        ).status_code
        == 422
    )
    assert (
        client.patch(path + "/assignee", headers=admin, json={"assignee_id": 99999}).status_code
        == 422
    )
    assert (
        client.patch(
            path + "/assignee", headers=admin, json={"assignee_id": accounts["agent"]["id"]}
        ).status_code
        == 200
    )
    agent = accounts["agent"]["headers"]
    assert client.get(path, headers=agent).status_code == 200
    assert len(client.get("/tickets", headers=agent).json()) == 1
    assert client.patch(path, headers=agent, json={"priority": "low"}).status_code == 200
    assert client.delete(path, headers=agent).status_code == 403
    assert (
        client.patch(path + "/assignee", headers=admin, json={"assignee_id": None}).status_code
        == 200
    )
    assert client.get(path, headers=agent).status_code == 404


def test_status_transitions(client, accounts, ticket):
    path = "/tickets/" + str(ticket["id"]) + "/status"
    assert (
        client.patch(
            path, headers=accounts["owner"]["headers"], json={"status": "in_progress"}
        ).status_code
        == 403
    )
    headers = accounts["admin"]["headers"]
    assert client.patch(path, headers=headers, json={"status": "resolved"}).status_code == 409
    for status in ["in_progress", "resolved", "closed", "open"]:
        response = client.patch(path, headers=headers, json={"status": status})
        assert response.status_code == 200
        assert response.json()["status"] == status
    assert client.patch(path, headers=headers, json={"status": "invalid"}).status_code == 422


@pytest.mark.parametrize(
    "values",
    [
        {"title": " "},
        {"title": None},
        {"description": ""},
        {"priority": "invalid"},
        {"priority": None},
        {"owner_id": 4},
        {"status": "closed"},
    ],
)
def test_invalid_ticket_update(client, accounts, ticket, values):
    assert (
        client.patch(
            "/tickets/" + str(ticket["id"]), headers=accounts["owner"]["headers"], json=values
        ).status_code
        == 422
    )


def test_create_validation_filters_and_pagination(client, accounts, ticket):
    headers = accounts["owner"]["headers"]
    for values in [
        {"title": " ", "description": "text"},
        {"title": "A", "description": "B", "owner_id": 5},
    ]:
        assert client.post("/tickets", headers=headers, json=values).status_code == 422
    assert (
        len(client.get("/tickets?priority=high&status=open&limit=1", headers=headers).json()) == 1
    )
    assert client.get("/tickets?priority=low", headers=headers).json() == []
    assert client.get("/tickets?offset=1", headers=headers).json() == []
    assert client.get("/tickets?limit=101", headers=headers).status_code == 422
    assert client.get("/tickets?offset=-1", headers=headers).status_code == 422
    assert client.get("/tickets/999999", headers=headers).status_code == 404


def test_history_failure_rolls_back_ticket(client, accounts, ticket):
    from sqlalchemy import event
    from sqlalchemy.exc import IntegrityError

    def fail_history(mapper, connection, target):
        raise IntegrityError("forced test failure", {}, Exception("history failed"))

    event.listen(TicketHistory, "before_insert", fail_history)
    path = "/tickets/" + str(ticket["id"])
    headers = accounts["owner"]["headers"]
    try:
        response = client.patch(path, headers=headers, json={"title": "Must roll back"})
        assert response.status_code == 409
    finally:
        event.remove(TicketHistory, "before_insert", fail_history)
    assert client.get(path, headers=headers).json()["title"] == ticket["title"]
    assert len(client.get(path + "/history", headers=headers).json()) == 1


def test_deleting_assignee_keeps_ticket_and_history(client, accounts, ticket):
    path = "/tickets/" + str(ticket["id"])
    admin = accounts["admin"]["headers"]
    agent = accounts["agent"]["headers"]
    client.patch(path + "/assignee", headers=admin, json={"assignee_id": accounts["agent"]["id"]})
    client.patch(path, headers=agent, json={"title": "Changed by agent"})
    assert client.delete("/users/" + str(accounts["agent"]["id"]), headers=admin).status_code == 204
    saved = client.get(path, headers=admin).json()
    assert saved["assignee_id"] is None
    assert saved["title"] == "Changed by agent"
    entries = client.get(path + "/history", headers=admin).json()
    assert entries[-1]["actor_id"] is None
