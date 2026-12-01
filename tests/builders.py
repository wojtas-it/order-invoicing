from datetime import datetime
from decimal import Decimal
from typing import Any

from app.domain.customer import Customer
from app.domain.discounts import NoDiscount
from app.domain.order import Order, OrderStatus
from app.domain.order_item import OrderItem
from app.domain.pricing import PriceCalculator
from app.domain.product import Product
from app.domain.shipping import ShippingCostPolicy, ShippingMethod
from app.domain.vat import VatRate

ORDER_DATE = datetime(2026, 11, 15, 12, 0)


def make_customer(**overrides: Any) -> Customer:
    data = {
        "name": "Jan Kowalski",
        "email": "jan.kowalski@example.com",
        "street": "ul. Długa 5",
        "city": "Kraków",
        "postal_code": "30-001",
        "tax_id": None,
    }
    data.update(overrides)
    return Customer(**data)


def make_product(
    unit_price_net: str = "10.00",
    vat_rate: VatRate = VatRate.STANDARD,
    name: str = "Kubek",
    active: bool = True,
) -> Product:
    return Product(
        name=name, unit_price_net=Decimal(unit_price_net), vat_rate=vat_rate, active=active
    )


def make_item(
    unit_price_net: str = "10.00",
    quantity: int = 1,
    vat_rate: VatRate = VatRate.STANDARD,
    name: str = "Kubek",
    product_id: int = 1,
) -> OrderItem:
    return OrderItem(
        product_id=product_id,
        name=name,
        quantity=quantity,
        unit_price_net=Decimal(unit_price_net),
        vat_rate=vat_rate,
    )


def make_order(status: OrderStatus = OrderStatus.NEW) -> Order:
    items = [make_item()]
    totals = PriceCalculator(ShippingCostPolicy()).calculate(
        items, NoDiscount(), ShippingMethod.COURIER
    )
    return Order(
        customer=make_customer(),
        items=items,
        shipping_method=ShippingMethod.COURIER,
        totals=totals,
        created_at=ORDER_DATE,
        status=status,
    )


def order_payload(product_id: int, quantity: int = 2, **overrides: Any) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "customer": {
            "name": "Jan Kowalski",
            "email": "jan.kowalski@example.com",
            "street": "ul. Długa 5",
            "city": "Kraków",
            "postal_code": "30-001",
            "tax_id": None,
        },
        "items": [{"product_id": product_id, "quantity": quantity}],
        "shipping_method": "courier",
        "discount_code": None,
    }
    payload.update(overrides)
    return payload
