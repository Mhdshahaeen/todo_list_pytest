def test_todos_requires_auth(client):
    r = client.get("/todos")
    assert r.status_code == 401


def test_create_list_update_delete_todo(client, user_token):
    # create
    r = client.post("/todos", json={"title": "t1", "description": "d1"}, headers=user_token)
    assert r.status_code == 201
    todo = r.json()
    todo_id = todo["id"]
    assert todo["title"] == "t1"
    assert todo["is_done"] is False

    # list
    r = client.get("/todos?skip=0&limit=50", headers=user_token)
    assert r.status_code == 200
    items = r.json()
    assert any(x["id"] == todo_id for x in items)

    # update
    r = client.patch(f"/todos/{todo_id}", json={"is_done": True}, headers=user_token)
    assert r.status_code == 200
    assert r.json()["is_done"] is True

    # delete
    r = client.delete(f"/todos/{todo_id}", headers=user_token)
    assert r.status_code == 204

    # get after delete
    r = client.get(f"/todos/{todo_id}", headers=user_token)
    assert r.status_code == 404


def test_user_cannot_access_other_users_todo(client, user_token, user2_token):
    # user1 creates
    r = client.post("/todos", json={"title": "secret", "description": None}, headers=user_token)
    assert r.status_code == 201
    todo_id = r.json()["id"]

    # user2 tries to read -> 404 (because filtered by owner)
    r = client.get(f"/todos/{todo_id}", headers=user2_token)
    assert r.status_code == 404

    # user2 tries to update -> 404
    r = client.patch(f"/todos/{todo_id}", json={"title": "hack"}, headers=user2_token)
    assert r.status_code == 404

    # user2 tries to delete -> 404
    r = client.delete(f"/todos/{todo_id}", headers=user2_token)
    assert r.status_code == 404
