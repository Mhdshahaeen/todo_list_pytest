def test_register_success(client):
    r = client.post("/auth/register", json={"email": "a@test.com", "password": "123456"})
    assert r.status_code == 201
    data = r.json()
    assert "id" in data
    assert data["email"] == "a@test.com"


def test_register_duplicate(client):
    client.post("/auth/register", json={"email": "dup@test.com", "password": "123456"})
    r = client.post("/auth/register", json={"email": "dup@test.com", "password": "123456"})
    assert r.status_code == 400


def test_login_success(client):
    client.post("/auth/register", json={"email": "login@test.com", "password": "123456"})
    r = client.post(
        "/auth/login",
        data={"username": "login@test.com", "password": "123456"},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert r.status_code == 200
    body = r.json()
    assert "access_token" in body
    assert body["token_type"] == "bearer"


def test_login_wrong_password(client):
    client.post("/auth/register", json={"email": "bad@test.com", "password": "123456"})
    r = client.post(
        "/auth/login",
        data={"username": "bad@test.com", "password": "wrong"},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert r.status_code == 401
