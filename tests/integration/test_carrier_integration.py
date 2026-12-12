import json

import httpx

from tests.integration.api_helpers import CARRIER_API_KEY, place_paid_order


def test_shipping_paid_order_registers_shipment_at_carrier(client, carrier_api):
    # Given
    order_id = place_paid_order(client)
    shipments = carrier_api.post("/shipments").respond(201, json={"tracking_number": "PL123456"})

    # When
    response = client.post(f"/api/orders/{order_id}/ship")

    # Then
    assert response.status_code == 200
    assert response.json()["status"] == "shipped"
    assert response.json()["tracking_number"] == "PL123456"
    sent_request = shipments.calls.last.request
    assert sent_request.headers["Authorization"] == f"Bearer {CARRIER_API_KEY}"
    assert json.loads(sent_request.content)["receiver"]["postal_code"] == "30-001"


def test_carrier_server_error_keeps_order_paid(client, carrier_api):
    # Given
    order_id = place_paid_order(client)
    carrier_api.post("/shipments").respond(503)

    # When
    response = client.post(f"/api/orders/{order_id}/ship")

    # Then
    assert response.status_code == 502
    order = client.get(f"/api/orders/{order_id}").json()
    assert order["status"] == "paid"
    assert order["tracking_number"] is None


def test_carrier_timeout_is_reported_as_bad_gateway(client, carrier_api):
    # Given
    order_id = place_paid_order(client)
    carrier_api.post("/shipments").mock(side_effect=httpx.ConnectTimeout("timeout"))

    # When
    response = client.post(f"/api/orders/{order_id}/ship")

    # Then
    assert response.status_code == 502
    assert "przewoźnikiem" in response.json()["detail"]
