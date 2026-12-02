def test_login_demo_customer(client):
    res = client.post("/api/auth/login", json={"email": "aditi.sharma@email.com", "password": "demo1234"})
    assert res.status_code == 200
    body = res.json()
    assert body["user"]["role"] == "customer"
    assert body["access_token"]


def test_login_rejects_bad_password(client):
    res = client.post("/api/auth/login", json={"email": "aditi.sharma@email.com", "password": "wrong"})
    assert res.status_code == 401


def test_register_and_me(client):
    res = client.post(
        "/api/auth/register",
        json={"name": "Kiran Rao", "email": "kiran@example.com", "password": "secret1", "phone": "99999"},
    )
    assert res.status_code == 200
    token = res.json()["access_token"]
    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["email"] == "kiran@example.com"


def test_customer_cannot_read_admin_stats(client, auth_headers):
    res = client.get("/api/admin/stats", headers=auth_headers)
    assert res.status_code == 403


def test_orders_are_user_scoped(client, auth_headers):
    created = client.post(
        "/api/orders",
        json={"items": [{"medicine_id": "med-001", "quantity": 1}], "payment_method": "upi"},
        headers=auth_headers,
    ).json()
    other = client.post(
        "/api/auth/register",
        json={"name": "Other", "email": "other@example.com", "password": "secret1"},
    ).json()
    res = client.get(f"/api/orders/{created['id']}", headers={"Authorization": f"Bearer {other['access_token']}"})
    assert res.status_code == 404


def test_seeded_addresses_and_payments(client, auth_headers):
    addresses = client.get("/api/addresses", headers=auth_headers)
    assert addresses.status_code == 200
    labels = {row["label"] for row in addresses.json()}
    assert "Home" in labels
    payments = client.get("/api/payments", headers=auth_headers)
    assert payments.status_code == 200
    assert len(payments.json()) >= 7
    assert {row["method"] for row in payments.json()} >= {"upi", "card", "cod"}


def test_analytics_ingest_and_admin_metrics(client, admin_headers):
    ingest = client.post(
        "/api/analytics/events",
        json={"events": [{"name": "add_to_cart"}, {"name": "purchase", "props": {"total": 500, "freeDelivery": True}}]},
    )
    assert ingest.status_code == 200
    metrics = client.get("/api/analytics/metrics", headers=admin_headers)
    assert metrics.status_code == 200
    body = metrics.json()
    assert body["adds"] >= 1
    assert body["purchases"] >= 1
    assert body["gmv"] >= 500
