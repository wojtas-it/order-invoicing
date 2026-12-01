from decimal import Decimal

import pytest

from app.domain.discounts import (
    DiscountCatalog,
    FixedAmountDiscount,
    NoDiscount,
    PercentageDiscount,
)
from app.domain.errors import UnknownDiscountCodeError


def test_percentage_discount_is_rounded_half_up_to_cents():
    # Given
    discount = PercentageDiscount(Decimal("10"))

    # When
    amount = discount.discount_for(Decimal("33.35"))

    # Then
    assert amount == Decimal("3.34")


def test_fixed_discount_cannot_exceed_order_value():
    # Given
    discount = FixedAmountDiscount(Decimal("20.00"))

    # When
    amount = discount.discount_for(Decimal("15.00"))

    # Then
    assert amount == Decimal("15.00")


def test_discount_code_is_case_insensitive():
    # Given
    catalog = DiscountCatalog({"WELCOME10": PercentageDiscount(Decimal("10"))})

    # When
    policy = catalog.resolve("  welcome10 ")

    # Then
    assert policy == PercentageDiscount(Decimal("10"))


def test_unknown_discount_code_is_rejected():
    # Given
    catalog = DiscountCatalog({"WELCOME10": PercentageDiscount(Decimal("10"))})

    # When
    with pytest.raises(UnknownDiscountCodeError) as error:
        catalog.resolve("FREE100")

    # Then
    assert "FREE100" in str(error.value)


def test_empty_discount_code_means_no_discount():
    # Given
    catalog = DiscountCatalog()

    # When
    policy = catalog.resolve("")

    # Then
    assert isinstance(policy, NoDiscount)
