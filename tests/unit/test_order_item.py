from decimal import Decimal

import pytest

from app.domain.errors import ValidationError
from app.domain.order_item import OrderItem
from app.domain.vat import VatRate
from tests.builders import make_item, make_product


def test_item_net_total_is_unit_price_times_quantity():
    # Given
    item = make_item(unit_price_net="24.39", quantity=3)

    # When
    net_total = item.net_total

    # Then
    assert net_total == Decimal("73.17")


def test_item_with_zero_quantity_is_rejected():
    # Given
    quantity = 0

    # When
    with pytest.raises(ValidationError) as error:
        make_item(quantity=quantity)

    # Then
    assert "Ilość" in str(error.value)


def test_item_copies_name_price_and_vat_rate_from_product():
    # Given
    product = make_product(name="Książka", unit_price_net="59.90", vat_rate=VatRate.SUPER_REDUCED)
    product.id = 7

    # When
    item = OrderItem.from_product(product, quantity=2)

    # Then
    assert item == OrderItem(
        product_id=7,
        name="Książka",
        quantity=2,
        unit_price_net=Decimal("59.90"),
        vat_rate=VatRate.SUPER_REDUCED,
    )
