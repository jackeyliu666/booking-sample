import pytest
from fastapi.testclient import TestClient

from app import main
from app.main import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_state():
    main._bookings.clear()
    main._next_id = 1
    yield


def test_root():
    res = client.get("/")
    assert res.status_code == 200
    assert res.json()["docs"] == "/docs"


def test_health():
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok"}


def test_list_facilities():
    res = client.get("/facilities")
    assert res.status_code == 200
    assert len(res.json()) == 3


def test_create_booking():
    res = client.post("/bookings", json={
        "facility_id": "guest-room",
        "booking_date": "2026-08-01",
        "start": "10:00:00",
        "end": "12:00:00",
        "resident": "101",
    })
    assert res.status_code == 201
    assert res.json()["id"] == 1


def test_duplicate_booking_is_rejected():
    payload = {
        "facility_id": "guest-room",
        "booking_date": "2026-08-01",
        "start": "10:00:00",
        "end": "12:00:00",
        "resident": "101",
    }
    client.post("/bookings", json=payload)
    res = client.post("/bookings", json=payload)
    assert res.status_code == 409


def test_invalid_time_range_is_rejected():
    res = client.post("/bookings", json={
        "facility_id": "guest-room",
        "booking_date": "2026-08-01",
        "start": "12:00:00",
        "end": "10:00:00",
        "resident": "101",
    })
    assert res.status_code == 400


def test_cancel_booking():
    client.post("/bookings", json={
        "facility_id": "parking",
        "booking_date": "2026-08-01",
        "start": "09:00:00",
        "end": "10:00:00",
        "resident": "202",
    })
    assert client.delete("/bookings/1").status_code == 204
    assert client.get("/bookings").json() == []
