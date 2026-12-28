def test_comment_crud_permissions(client, accounts, ticket):
    path = "/tickets/" + str(ticket["id"]) + "/comments"
    owner = accounts["owner"]["headers"]
    other = accounts["other"]["headers"]
    admin = accounts["admin"]["headers"]
    assert client.post(path, headers=other, json={"body": "No access"}).status_code == 404
    assert client.get(path, headers=other).status_code == 404
    assert (
        client.post(
            path, headers=owner, json={"body": "Text", "author_id": accounts["other"]["id"]}
        ).status_code
        == 422
    )
    assert client.post(path, headers=owner, json={"body": "   "}).status_code == 422
    response = client.post(path, headers=owner, json={"body": " Please help "})
    assert response.status_code == 201
    comment = response.json()
    assert comment["author_id"] == accounts["owner"]["id"]
    assert comment["body"] == "Please help"
    comment_path = "/comments/" + str(comment["id"])
    assert client.get(comment_path, headers=owner).status_code == 200
    assert len(client.get(path, headers=owner).json()) == 1
    assert client.get(comment_path, headers=other).status_code == 404
    assert client.patch(comment_path, headers=other, json={"body": "No"}).status_code == 404
    assert client.delete(comment_path, headers=other).status_code == 404
    assert (
        client.patch(comment_path, headers=owner, json={"body": "Fixed"}).json()["body"] == "Fixed"
    )
    client.patch(
        "/tickets/" + str(ticket["id"]) + "/assignee",
        headers=admin,
        json={"assignee_id": accounts["agent"]["id"]},
    )
    agent = accounts["agent"]["headers"]
    assert client.get(comment_path, headers=agent).status_code == 200
    assert client.patch(comment_path, headers=agent, json={"body": "No"}).status_code == 403
    assert client.delete(comment_path, headers=agent).status_code == 403
    assert client.delete(comment_path, headers=admin).status_code == 204
    assert client.get(comment_path, headers=owner).status_code == 404
    assert client.delete(comment_path, headers=owner).status_code == 404
    assert (
        client.post("/tickets/99999/comments", headers=owner, json={"body": "Missing"}).status_code
        == 404
    )
