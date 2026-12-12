from tests.builders import order_payload
from tests.integration.api_helpers import add_product, place_order


def test_created_order_has_calculated_totals(client):
    # Given
    product_id = add_product(client, unit_price_net="24.39")
    payload = order_payload(product_id, quantity=2)

    # When
    response = client.post("/api/orders", json=payload)

    # Then
    assert response.status_code == 201
    body = response.json()
    assert body["status"] == "new"
    assert body["totals"]["shipping_net"] == "13.00"
    assert body["totals"]["total_net"] == "61.78"
    assert body["totals"]["total_gross"] == "75.99"


def test_created_order_can_be_fetched_by_id(client):
    # Given
    order_id = place_order(client)

    # When
    response = client.get(f"/api/orders/{order_id}")

    # Then
    assert response.status_code == 200
    assert response.json()["customer"]["name"] == "Jan Kowalski"
    assert response.json()["items"][0]["quantity"] == 2


def test_order_with_invalid_nip_is_rejected(client):
    # Given
    payload = order_payload(add_product(client))
    payload["customer"]["tax_id"] = "1234563219"

    # When
    response = client.post("/api/orders", json=payload)

    # Then
    assert response.status_code == 422
    assert "NIP" in response.json()["detail"]


def test_order_with_unknown_discount_code_is_rejected(client):
    # Given
    payload = order_payload(add_product(client), discount_code="FREE100")

    # When
    response = client.post("/api/orders", json=payload)

    # Then
    assert response.status_code == 422
    assert client.get("/api/orders").json() == []


def test_fetching_missing_order_returns_not_found(client):
    # Given
    missing_order_id = 999

    # When
    response = client.get(f"/api/orders/{missing_order_id}")

    # Then
    assert response.status_code == 404


def test_unpaid_order_cannot_be_shipped(client, carrier_api):
    # Given
    order_id = place_order(client)
    shipments = carrier_api.post("/shipments")

    # When
    response = client.post(f"/api/orders/{order_id}/ship")

    # Then
    assert response.status_code == 409
    assert not shipments.called


def test_cancelled_order_cannot_be_paid(client):
    # Given
    order_id = place_order(client)
    client.post(f"/api/orders/{order_id}/cancel")

    # When
    response = client.post(f"/api/orders/{order_id}/pay")

    # Then
    assert response.status_code == 409
    assert client.get(f"/api/orders/{order_id}").json()["status"] == "cancelled"


def test_orders_can_be_filtered_by_status(client):
    # Given
    product_id = add_product(client)
    paid_order_id = place_order(client, product_id)
    place_order(client, product_id)
    client.post(f"/api/orders/{paid_order_id}/pay")

    # When
    response = client.get("/api/orders", params={"status": "paid"})

    # Then
    assert [order["id"] for order in response.json()] == [paid_order_id]
