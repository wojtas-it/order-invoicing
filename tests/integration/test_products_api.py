from tests.builders import order_payload
from tests.integration.api_helpers import add_product, place_order


def test_created_product_has_gross_price(client):
    # Given
    payload = {"name": "Pendrive 64 GB", "unit_price_net": "39.90", "vat_rate": 23}

    # When
    response = client.post("/api/products", json=payload)

    # Then
    assert response.status_code == 201
    assert response.json()["unit_price_gross"] == "49.08"
    assert response.json()["active"] is True


def test_price_change_does_not_affect_placed_order(client):
    # Given
    product_id = add_product(client, name="Mysz", unit_price_net="89.00")
    order_id = place_order(client, product_id)
    new_price = {"name": "Mysz", "unit_price_net": "99.00", "vat_rate": 23}

    # When
    client.put(f"/api/products/{product_id}", json=new_price)

    # Then
    order = client.get(f"/api/orders/{order_id}").json()
    assert order["items"][0]["unit_price_net"] == "89.00"
    assert client.get(f"/api/products/{product_id}").json()["unit_price_net"] == "99.00"


def test_withdrawn_product_cannot_be_ordered(client):
    # Given
    product_id = add_product(client, name="Stary model", active=False)

    # When
    response = client.post("/api/orders", json=order_payload(product_id))

    # Then
    assert response.status_code == 422
    assert "wycofany" in response.json()["detail"]


def test_active_only_filter_skips_withdrawn_products(client):
    # Given
    add_product(client, name="Mysz")
    add_product(client, name="Stary model", active=False)

    # When
    response = client.get("/api/products", params={"active_only": True})

    # Then
    assert [product["name"] for product in response.json()] == ["Mysz"]
