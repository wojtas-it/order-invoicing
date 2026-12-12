from fastapi.testclient import TestClient

from tests.builders import order_payload

CARRIER_API_URL = "https://carrier.test/api"
CARRIER_API_KEY = "test-key"


def add_product(
    client: TestClient,
    unit_price_net: str = "24.39",
    vat_rate: int = 23,
    name: str = "Kubek",
    active: bool = True,
) -> int:
    payload = {"name": name, "unit_price_net": unit_price_net, "vat_rate": vat_rate}
    response = client.post("/api/products", json={**payload, "active": active})
    assert response.status_code == 201
    return response.json()["id"]


def place_order(client: TestClient, product_id: int | None = None, **overrides) -> int:
    if product_id is None:
        product_id = add_product(client)
    response = client.post("/api/orders", json=order_payload(product_id, **overrides))
    assert response.status_code == 201
    return response.json()["id"]


def place_paid_order(client: TestClient) -> int:
    order_id = place_order(client)
    assert client.post(f"/api/orders/{order_id}/pay").status_code == 200
    return order_id
