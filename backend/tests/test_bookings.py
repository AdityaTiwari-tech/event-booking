import pytest
from test_events import EVENT, create


@pytest.fixture
def event_id(client, admin_headers):
    return create(client, admin_headers).json()["id"]


def book(client, headers, event_id, tickets=2):
    return client.post(f"/api/events/{event_id}/book",
                       json={"tickets": tickets}, headers=headers)


def seats_left(client, headers):
    return client.get("/api/events", headers=headers).json()[0]["seats_available"]


def my_bookings(client, headers):
    return client.get("/api/bookings/me", headers=headers).json()


def test_booking_is_recorded_and_seats_decrease(client, user_headers, event_id):
    res = book(client, user_headers, event_id)
    assert res.status_code == 201
    assert res.json()["tickets"] == 2
    assert res.json()["total_price"] == 1000
    assert res.json()["status"] == "confirmed"
    assert res.json()["booked_at"]
    assert seats_left(client, user_headers) == 98


@pytest.mark.parametrize("tickets", [0, -1, 2.5, "2", True])
def test_invalid_ticket_count(client, user_headers, event_id, tickets):
    assert book(client, user_headers, event_id, tickets).status_code == 422
    assert seats_left(client, user_headers) == 100


def test_cannot_overbook(client, user_headers, event_id):
    assert book(client, user_headers, event_id, 101).status_code == 409
    assert seats_left(client, user_headers) == 100


def test_cannot_book_past_event(client, admin_headers, user_headers):
    past = create(client, admin_headers, starts_at="2020-01-01T18:00:00Z")
    assert book(client, user_headers, past.json()["id"]).status_code == 409


def test_cannot_book_missing_event(client, user_headers):
    res = book(client, user_headers, 999)
    assert res.json()["detail"] == "Event not found"


def test_price_change_keeps_old_total(client, admin_headers, user_headers, event_id):
    book(client, user_headers, event_id)
    client.put(f"/api/events/{event_id}",
               json={**EVENT, "price": 900}, headers=admin_headers)
    assert my_bookings(client, user_headers)[0]["total_price"] == 1000


def test_users_see_only_their_bookings(client, admin_headers, user_headers, event_id):
    book(client, user_headers, event_id, 1)
    book(client, admin_headers, event_id, 3)
    assert [b["tickets"] for b in my_bookings(client, user_headers)] == [1]


def test_booking_requires_login(client, event_id):
    assert book(client, None, event_id).status_code == 401


def test_cannot_delete_booked_event(client, admin_headers, user_headers, event_id):
    book(client, user_headers, event_id)
    res = client.delete(f"/api/events/{event_id}", headers=admin_headers)
    assert res.status_code == 409
def cancel(client, headers, booking_id):
    return client.post(f"/api/bookings/{booking_id}/cancel", headers=headers)


@pytest.fixture
def booking_id(client, user_headers, event_id):
    return book(client, user_headers, event_id).json()["id"]


def test_owner_can_cancel(client, user_headers, booking_id):
    res = cancel(client, user_headers, booking_id)
    assert res.status_code == 200
    assert res.json()["status"] == "cancelled"
    assert seats_left(client, user_headers) == 100


def test_cannot_cancel_someone_elses_booking(client, admin_headers, booking_id):
    # Even an admin can't cancel another user's booking.
    assert cancel(client, admin_headers, booking_id).status_code == 403
    assert seats_left(client, admin_headers) == 98


def test_cannot_cancel_twice(client, user_headers, booking_id):
    cancel(client, user_headers, booking_id)
    assert cancel(client, user_headers, booking_id).status_code == 409
    assert seats_left(client, user_headers) == 100


def test_cannot_cancel_after_event_starts(client, admin_headers, user_headers,
                                          event_id, booking_id):
    client.put(f"/api/events/{event_id}",
               json={**EVENT, "starts_at": "2020-01-01T18:00:00Z"},
               headers=admin_headers)
    assert cancel(client, user_headers, booking_id).status_code == 409
    assert my_bookings(client, user_headers)[0]["status"] == "confirmed"


def test_cannot_cancel_missing_booking(client, user_headers):
    res = cancel(client, user_headers, 999)
    assert res.status_code == 404
    assert res.json()["detail"] == "Booking not found"


def test_cancel_requires_login(client, booking_id):
    assert cancel(client, None, booking_id).status_code == 401
    