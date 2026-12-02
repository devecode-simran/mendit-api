def test_health(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "ok"
    assert body["app"] == "MediDash"


def test_list_medicines(client):
    res = client.get("/api/medicines")
    assert res.status_code == 200
    assert len(res.json()) >= 20


def test_medicine_not_found(client):
    res = client.get("/api/medicines/missing")
    assert res.status_code == 404
    assert res.json()["detail"] == "Medicine not found"


def test_search(client):
    res = client.get("/api/medicines/search", params={"q": "paracetamol"})
    assert res.status_code == 200
    names = [m["name"].lower() for m in res.json()]
    assert any("paracetamol" in name for name in names)


def test_create_order_requires_auth(client):
    res = client.post("/api/orders", json={"items": [{"medicine_id": "med-001", "quantity": 1}]})
    assert res.status_code == 401


def test_create_order_rejects_empty_cart(client, auth_headers):
    res = client.post("/api/orders", json={"items": []}, headers=auth_headers)
    assert res.status_code == 400
    assert "empty" in res.json()["detail"].lower()


def test_create_order_requires_prescription(client, auth_headers):
    res = client.post(
        "/api/orders",
        json={"items": [{"medicine_id": "med-006", "quantity": 1}], "payment_method": "upi"},
        headers=auth_headers,
    )
    assert res.status_code == 400
    assert "prescription" in res.json()["detail"].lower() or "callback" in res.json()["detail"].lower()


def test_create_order_allows_doctor_callback(client, auth_headers):
    res = client.post(
        "/api/orders",
        json={
            "items": [{"medicine_id": "med-006", "quantity": 1}],
            "payment_method": "upi",
            "doctor_callback": True,
        },
        headers=auth_headers,
    )
    assert res.status_code == 200
    assert res.json()["items"][0]["prescription_required"] is True


def test_request_doctor_callback(client, auth_headers):
    res = client.post("/api/prescriptions/callback", headers=auth_headers)
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "pending"
    assert "callback" in body["filename"].lower()


def test_salt_substitutes_in_catalogue(client):
    dolo = client.get("/api/medicines/med-007").json()
    calpol = client.get("/api/medicines/med-029").json()
    assert dolo["stock"] == 0
    assert calpol["stock"] > 0
    assert calpol["generic_name"] == dolo["generic_name"]
    assert calpol["dosage"] == dolo["dosage"]


def test_create_order_success(client, auth_headers):
    res = client.post(
        "/api/orders",
        json={
            "items": [{"medicine_id": "med-001", "quantity": 2}],
            "payment_method": "upi",
            "address": {
                "label": "Home",
                "line": "12th Main, Indiranagar",
                "city": "Bengaluru",
                "pincode": "560038",
            },
        },
        headers=auth_headers,
    )
    assert res.status_code == 200
    body = res.json()
    assert body["id"].startswith("MD-")
    assert body["subtotal"] == 70
    assert body["delivery_fee"] == 29
    assert body["status"] == "Out for delivery"


def test_create_order_free_delivery(client, auth_headers):
    res = client.post(
        "/api/orders",
        json={
            "items": [{"medicine_id": "med-014", "quantity": 1}],
            "payment_method": "card",
        },
        headers=auth_headers,
    )
    assert res.status_code == 200
    body = res.json()
    assert body["subtotal"] == 849
    assert body["delivery_fee"] == 0
    assert body["discount"] == round(849 * 0.05, 2)


def test_tracking_for_new_order(client, auth_headers):
    created = client.post(
        "/api/orders",
        json={"items": [{"medicine_id": "med-003", "quantity": 1}], "payment_method": "cod"},
        headers=auth_headers,
    ).json()
    res = client.get(f"/api/orders/{created['id']}/tracking", headers=auth_headers)
    assert res.status_code == 200
    assert res.json()["order_id"] == created["id"]
    assert res.json()["partner_name"] == "Arjun"


def test_prescription_rejects_bad_type(client, auth_headers):
    res = client.post(
        "/api/prescriptions",
        json={"filename": "notes.txt", "content_type": "text/plain"},
        headers=auth_headers,
    )
    assert res.status_code == 400


def test_admin_stats(client, admin_headers):
    res = client.get("/api/admin/stats", headers=admin_headers)
    assert res.status_code == 200
    body = res.json()
    assert body["total_orders"] >= 3
    assert "revenue" in body
    assert body["customers"] >= 2
    assert len(body["weekly_volume"]) == 7
    assert 0 <= body["delivered_share"] <= 1


def test_order_decrements_stock(client, auth_headers):
    before = client.get("/api/medicines/med-001").json()["stock"]
    res = client.post(
        "/api/orders",
        json={"items": [{"medicine_id": "med-001", "quantity": 2}], "payment_method": "upi"},
        headers=auth_headers,
    )
    assert res.status_code == 200
    after = client.get("/api/medicines/med-001").json()["stock"]
    assert after == before - 2


def test_order_persists_after_reconnect(client, auth_headers):
    from db.session import reset_engine
    from store import store

    created = client.post(
        "/api/orders",
        json={"items": [{"medicine_id": "med-003", "quantity": 1}], "payment_method": "cod"},
        headers=auth_headers,
    ).json()
    reset_engine()
    store.init()
    res = client.get(f"/api/orders/{created['id']}", headers=auth_headers)
    assert res.status_code == 200
    assert res.json()["id"] == created["id"]
    assert res.json()["items"][0]["name"] == "ORS Sachets"
