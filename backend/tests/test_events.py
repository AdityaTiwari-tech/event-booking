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
import pytest


@pytest.fixture
def sample_events(client, admin_headers):
    create(client, admin_headers, code="B", name="Cricket Final",
           venue="Sports Arena", category="sports", price=1500,
           starts_at="2030-08-01T18:00:00Z")
    create(client, admin_headers, code="A")
    create(client, admin_headers, code="OLD", starts_at="2020-01-01T18:00:00Z")


def codes(response):
    return [event["code"] for event in response.json()]


def test_list_shows_upcoming_events_soonest_first(client, user_headers, sample_events):
    res = client.get("/api/events", headers=user_headers)
    assert res.status_code == 200
    assert codes(res) == ["A", "B"]


def test_list_requires_login(client):
    assert client.get("/api/events").status_code == 401


@pytest.mark.parametrize("filters, expected", [
    ({"name": "rock"}, ["A"]),
    ({"venue": "arena"}, ["B"]),
    ({"category": "sports"}, ["B"]),
    ({"date_from": "2030-07-01T00:00:00Z"}, ["B"]),
    ({"date_to": "2030-07-01T00:00:00Z"}, ["A"]),
    ({"min_price": 400, "max_price": 600}, ["A"]),
])
def test_search(client, user_headers, sample_events, filters, expected):
    res = client.get("/api/events/search", params=filters, headers=user_headers)
    assert res.status_code == 200
    assert codes(res) == expected
def test_admin_can_update_event(client, admin_headers):
    event_id = create(client, admin_headers).json()["id"]
    res = client.put(f"/api/events/{event_id}",
                     json={**EVENT, "name": "Jazz Night"}, headers=admin_headers)
    assert res.status_code == 200
    assert res.json()["name"] == "Jazz Night"


def test_update_rejects_duplicate_code(client, admin_headers):
    create(client, admin_headers)
    event_id = create(client, admin_headers, code="CON-002").json()["id"]
    res = client.put(f"/api/events/{event_id}", json=EVENT, headers=admin_headers)
    assert res.status_code == 409


def test_admin_can_delete_event(client, admin_headers):
    event_id = create(client, admin_headers).json()["id"]
    res = client.delete(f"/api/events/{event_id}", headers=admin_headers)
    assert res.status_code == 204
    assert client.get("/api/events", headers=admin_headers).json() == []


def test_admin_can_add_seats(client, admin_headers):
    event_id = create(client, admin_headers).json()["id"]
    res = client.post(f"/api/events/{event_id}/add-seats",
                      json={"seats": 50}, headers=admin_headers)
    assert res.status_code == 200
    assert res.json()["seats_available"] == 150


@pytest.mark.parametrize("seats", [0, -5, 2.5, "10"])
def test_invalid_seats_are_rejected(client, admin_headers, seats):
    event_id = create(client, admin_headers).json()["id"]
    res = client.post(f"/api/events/{event_id}/add-seats",
                      json={"seats": seats}, headers=admin_headers)
    assert res.status_code == 422


CHANGES = [("PUT", "/api/events/999", EVENT),
           ("DELETE", "/api/events/999", None),
           ("POST", "/api/events/999/add-seats", {"seats": 5})]


@pytest.mark.parametrize("method, url, body", CHANGES)
def test_changes_are_admin_only(client, user_headers, method, url, body):
    res = client.request(method, url, json=body, headers=user_headers)
    assert res.status_code == 403


@pytest.mark.parametrize("method, url, body", CHANGES)
def test_missing_event(client, admin_headers, method, url, body):
    res = client.request(method, url, json=body, headers=admin_headers)
    assert res.status_code == 404
    assert res.json()["detail"] == "Event not found"
def test_admin_can_update_event(client, admin_headers):
    event_id = create(client, admin_headers).json()["id"]
    res = client.put(f"/api/events/{event_id}",
                     json={**EVENT, "name": "Jazz Night"}, headers=admin_headers)
    assert res.status_code == 200
    assert res.json()["name"] == "Jazz Night"


def test_update_rejects_duplicate_code(client, admin_headers):
    create(client, admin_headers)
    event_id = create(client, admin_headers, code="CON-002").json()["id"]
    res = client.put(f"/api/events/{event_id}", json=EVENT, headers=admin_headers)
    assert res.status_code == 409


def test_admin_can_delete_event(client, admin_headers):
    event_id = create(client, admin_headers).json()["id"]
    res = client.delete(f"/api/events/{event_id}", headers=admin_headers)
    assert res.status_code == 204
    assert client.get("/api/events", headers=admin_headers).json() == []


def test_admin_can_add_seats(client, admin_headers):
    event_id = create(client, admin_headers).json()["id"]
    res = client.post(f"/api/events/{event_id}/add-seats",
                      json={"seats": 50}, headers=admin_headers)
    assert res.status_code == 200
    assert res.json()["seats_available"] == 150


@pytest.mark.parametrize("seats", [0, -5, 2.5, "10"])
def test_invalid_seats_are_rejected(client, admin_headers, seats):
    event_id = create(client, admin_headers).json()["id"]
    res = client.post(f"/api/events/{event_id}/add-seats",
                      json={"seats": seats}, headers=admin_headers)
    assert res.status_code == 422


CHANGES = [("PUT", "/api/events/999", EVENT),
           ("DELETE", "/api/events/999", None),
           ("POST", "/api/events/999/add-seats", {"seats": 5})]


@pytest.mark.parametrize("method, url, body", CHANGES)
def test_changes_are_admin_only(client, user_headers, method, url, body):
    res = client.request(method, url, json=body, headers=user_headers)
    assert res.status_code == 403


@pytest.mark.parametrize("method, url, body", CHANGES)
def test_missing_event(client, admin_headers, method, url, body):
    res = client.request(method, url, json=body, headers=admin_headers)
    assert res.status_code == 404
    assert res.json()["detail"] == "Event not found"