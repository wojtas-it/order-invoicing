from decimal import Decimal

import pytest

from app.domain.discounts import FixedAmountDiscount, NoDiscount
from app.domain.pricing import PriceCalculator
from app.domain.shipping import ShippingCostPolicy, ShippingMethod
from app.domain.vat import VatRate
from tests.builders import make_item


@pytest.fixture
def calculator() -> PriceCalculator:
    return PriceCalculator(ShippingCostPolicy())


def test_vat_is_calculated_separately_for_each_rate(calculator):
    # Given
    items = [
        make_item(unit_price_net="100.00", vat_rate=VatRate.STANDARD),
        make_item(unit_price_net="100.00", vat_rate=VatRate.REDUCED),
    ]

    # When
    totals = calculator.calculate(items, NoDiscount(), ShippingMethod.COURIER)

    # Then
    vat_by_rate = {line.rate: line.vat for line in totals.vat_summary}
    assert vat_by_rate == {VatRate.STANDARD: Decimal("23.00"), VatRate.REDUCED: Decimal("8.00")}
    assert totals.total_gross == Decimal("231.00")


def test_shipping_is_charged_below_free_shipping_threshold(calculator):
    # Given
    items = [make_item(unit_price_net="30.00")]

    # When
    totals = calculator.calculate(items, NoDiscount(), ShippingMethod.COURIER)

    # Then
    assert totals.shipping_net == Decimal("13.00")
    assert totals.total_gross == Decimal("52.89")


def test_shipping_is_free_when_order_reaches_threshold(calculator):
    # Given
    items = [make_item(unit_price_net="200.00", vat_rate=VatRate.ZERO)]

    # When
    totals = calculator.calculate(items, NoDiscount(), ShippingMethod.PARCEL_LOCKER)

    # Then
    assert totals.shipping_net == Decimal("0.00")
    assert totals.total_gross == Decimal("200.00")


def test_discount_is_split_proportionally_between_vat_rates(calculator):
    # Given
    items = [
        make_item(unit_price_net="200.00", vat_rate=VatRate.STANDARD),
        make_item(unit_price_net="100.00", vat_rate=VatRate.REDUCED),
    ]
    discount = FixedAmountDiscount(Decimal("10.00"))

    # When
    totals = calculator.calculate(items, discount, ShippingMethod.COURIER)

    # Then
    net_by_rate = {line.rate: line.net for line in totals.vat_summary}
    assert net_by_rate == {VatRate.STANDARD: Decimal("193.33"), VatRate.REDUCED: Decimal("96.67")}
    assert totals.total_net == Decimal("290.00")
