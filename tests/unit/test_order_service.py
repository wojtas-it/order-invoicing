from decimal import Decimal

import pytest

from app.domain.discounts import DiscountCatalog
from app.domain.errors import (
    CarrierUnavailableError,
    ProductUnavailableError,
    UnknownProductError,
)
from app.domain.order import OrderStatus
from app.domain.order_line import OrderLine
from app.domain.pricing import PriceCalculator
from app.domain.shipping import ShippingCostPolicy, ShippingMethod
from app.services.order_service import OrderService, PlaceOrderCommand
from tests.builders import ORDER_DATE, make_customer, make_order, make_product
from tests.fakes import (
    FixedClock,
    InMemoryOrderRepository,
    InMemoryProductRepository,
    RecordingCarrier,
)


def make_service(
    orders: InMemoryOrderRepository | None = None,
    products: InMemoryProductRepository | None = None,
    carrier: RecordingCarrier | None = None,
) -> OrderService:
    return OrderService(
        orders=orders or InMemoryOrderRepository(),
        products=products or InMemoryProductRepository(),
        calculator=PriceCalculator(ShippingCostPolicy()),
        discounts=DiscountCatalog(),
        carrier=carrier or RecordingCarrier(),
        clock=FixedClock(ORDER_DATE),
    )


def place_order_command(product_id: int, discount_code: str | None = None) -> PlaceOrderCommand:
    return PlaceOrderCommand(
        customer=make_customer(),
        lines=[OrderLine(product_id=product_id, quantity=1)],
        shipping_method=ShippingMethod.COURIER,
        discount_code=discount_code,
    )


def test_placed_order_takes_prices_from_catalog():
    # Given
    products = InMemoryProductRepository()
    product = products.add(make_product(name="Mysz", unit_price_net="30.00"))
    orders = InMemoryOrderRepository()
    service = make_service(orders=orders, products=products)

    # When
    order = service.place_order(place_order_command(product.id, discount_code="welcome10"))

    # Then
    assert orders.get(order.id) is order
    assert order.items[0].name == "Mysz"
    assert order.items[0].unit_price_net == Decimal("30.00")
    assert order.discount_code == "WELCOME10"
    assert order.totals.discount_net == Decimal("3.00")
    assert order.created_at == ORDER_DATE


def test_ordering_withdrawn_product_is_rejected():
    # Given
    products = InMemoryProductRepository()
    product = products.add(make_product(name="Stary model", active=False))
    orders = InMemoryOrderRepository()
    service = make_service(orders=orders, products=products)

    # When
    with pytest.raises(ProductUnavailableError) as error:
        service.place_order(place_order_command(product.id))

    # Then
    assert "Stary model" in str(error.value)
    assert orders.list_all() == []


def test_ordering_unknown_product_is_rejected():
    # Given
    service = make_service()

    # When
    with pytest.raises(UnknownProductError) as error:
        service.place_order(place_order_command(product_id=999))

    # Then
    assert "999" in str(error.value)


def test_shipping_sends_customer_address_to_carrier():
    # Given
    orders = InMemoryOrderRepository()
    carrier = RecordingCarrier(tracking_number="PL123")
    order = orders.add(make_order(status=OrderStatus.PAID))
    service = make_service(orders=orders, carrier=carrier)

    # When
    shipped = service.ship(order.id)

    # Then
    assert carrier.requests[0].postal_code == "30-001"
    assert carrier.requests[0].recipient_name == "Jan Kowalski"
    assert shipped.status == OrderStatus.SHIPPED
    assert shipped.tracking_number == "PL123"


def test_failed_shipment_leaves_order_paid():
    # Given
    orders = InMemoryOrderRepository()
    carrier = RecordingCarrier(error=CarrierUnavailableError("timeout"))
    order = orders.add(make_order(status=OrderStatus.PAID))
    service = make_service(orders=orders, carrier=carrier)

    # When
    with pytest.raises(CarrierUnavailableError):
        service.ship(order.id)

    # Then
    assert orders.get(order.id).status == OrderStatus.PAID
    assert orders.get(order.id).tracking_number is None
