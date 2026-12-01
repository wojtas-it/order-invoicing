from decimal import Decimal

import pytest

from app.domain.errors import ValidationError
from tests.builders import make_product


def test_product_gross_price_includes_vat():
    # Given
    product = make_product(unit_price_net="39.90")

    # When
    gross = product.unit_price_gross

    # Then
    assert gross == Decimal("49.08")


def test_product_with_zero_price_is_rejected():
    # Given
    unit_price_net = "0.00"

    # When
    with pytest.raises(ValidationError) as error:
        make_product(unit_price_net=unit_price_net)

    # Then
    assert "większa od zera" in str(error.value)


def test_product_price_with_more_than_two_decimal_places_is_rejected():
    # Given
    unit_price_net = "10.005"

    # When
    with pytest.raises(ValidationError) as error:
        make_product(unit_price_net=unit_price_net)

    # Then
    assert "dwa miejsca" in str(error.value)
