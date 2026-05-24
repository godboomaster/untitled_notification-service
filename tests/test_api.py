from unittest.mock import patch


def test_create_email_notification(client):
    payload = {
        "type": "email",
        "recipient": "test@example.com",
        "subject": "Hello",
        "message": "World",
    }
    resp = client.post("/api/v1/notifications", json=payload)
    assert resp.status_code == 201
    data = resp.get_json()
    assert data["status"] == "queued"
    assert "id" in data


def test_create_sms_notification(client):
    payload = {
        "type": "sms",
        "recipient": "+1 (555) 123-4567",
        "message": "SMS body",
    }
    resp = client.post("/api/v1/notifications", json=payload)
    assert resp.status_code == 201
    data = resp.get_json()
    assert data["status"] == "queued"


def test_create_notification_missing_fields(client):
    resp = client.post("/api/v1/notifications", json={"type": "email"})
    assert resp.status_code == 400
    assert "error" in resp.get_json()


def test_create_notification_invalid_email(client):
    resp = client.post("/api/v1/notifications", json={
        "type": "email",
        "recipient": "not-an-email",
        "message": "m",
    })
    assert resp.status_code == 400
    assert "email" in resp.get_json()["error"].lower()


def test_get_notification(client):
    create_resp = client.post("/api/v1/notifications", json={
        "type": "email",
        "recipient": "a@b.com",
        "message": "m",
    })
    nid = create_resp.get_json()["id"]

    get_resp = client.get(f"/api/v1/notifications/{nid}")
    assert get_resp.status_code == 200
    data = get_resp.get_json()
    assert data["id"] == nid
    assert data["status"] == "pending"


def test_list_notifications_with_pagination(client):
    for i in range(3):
        client.post("/api/v1/notifications", json={
            "type": "email",
            "recipient": f"user{i}@example.com",
            "message": f"msg {i}",
        })

    resp = client.get("/api/v1/notifications?limit=2&offset=0")
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["total"] == 3
    assert len(data["items"]) == 2


def test_list_notifications_filter_by_status(client):
    client.post("/api/v1/notifications", json={
        "type": "email",
        "recipient": "x@y.com",
        "message": "m",
    })

    resp = client.get("/api/v1/notifications?status=pending")
    assert resp.status_code == 200
    data = resp.get_json()
    assert all(n["status"] == "pending" for n in data["items"])
