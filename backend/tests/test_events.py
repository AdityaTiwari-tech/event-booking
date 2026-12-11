EVENT = {"code": "CON-001", "name": "Rock Night", "venue": "City Hall",
         "category": "concert", "starts_at": "2030-06-01T18:00:00Z",
         "price": 500, "seats_available": 100}


def create(client, headers=None, **changes):
    return client.post("/api/events", json={**EVENT, **changes}, headers=headers)


def test_admin_can_create_event(client, admin_headers):
    res = create(client, admin_headers)
    assert res.status_code == 201
    assert res.json()["id"]
    assert res.json()["code"] == "CON-001"


def test_normal_user_cannot_create_event(client, user_headers):
    assert create(client, user_headers).status_code == 403


def test_login_is_required(client):
    assert create(client).status_code == 401


def test_duplicate_code_is_rejected(client, admin_headers):
    create(client, admin_headers)
    assert create(client, admin_headers).status_code == 409


def test_negative_seats_are_rejected(client, admin_headers):
    assert create(client, admin_headers, seats_available=-1).status_code == 422