USER = {"email": "asha@example.com", "password": "secret123"}
REGISTER, LOGIN = "/api/auth/register", "/api/auth/login"


def test_register_creates_normal_user(client):
    res = client.post(REGISTER, json={**USER, "role": "admin"})
    assert res.status_code == 201
    assert res.json()["role"] == "user"
    assert "password" not in res.text


def test_duplicate_email_is_rejected(client):
    client.post(REGISTER, json=USER)
    assert client.post(REGISTER, json=USER).status_code == 409


def test_short_password_is_rejected(client):
    res = client.post(REGISTER, json={**USER, "password": "123"})
    assert res.status_code == 422


def test_login_returns_token(client):
    client.post(REGISTER, json=USER)
    res = client.post(LOGIN, json=USER)
    assert res.status_code == 200
    assert res.json()["access_token"]
    assert res.json()["role"] == "user"


def test_wrong_password_is_rejected(client):
    client.post(REGISTER, json=USER)
    res = client.post(LOGIN, json={**USER, "password": "wrongpass1"})
    assert res.status_code == 401