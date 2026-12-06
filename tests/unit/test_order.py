import pytest

from app.domain.errors import InvalidStatusTransitionError
from app.domain.order import OrderStatus
from tests.builders import make_order


def test_new_order_can_be_paid():
    # Given
    order = make_order(status=OrderStatus.NEW)

    # When
    order.mark_paid()

    # Then
    assert order.status == OrderStatus.PAID


def test_unpaid_order_cannot_be_shipped():
    # Given
    order = make_order(status=OrderStatus.NEW)

    # When
    with pytest.raises(InvalidStatusTransitionError) as error:
        order.mark_shipped("TRACK123")

    # Then
    assert "„Nowe” na „Wysłane”" in str(error.value)
    assert order.status == OrderStatus.NEW
    assert order.tracking_number is None


def test_shipped_order_stores_tracking_number():
    # Given
    order = make_order(status=OrderStatus.PAID)

    # When
    order.mark_shipped("TRACK123")

    # Then
    assert order.status == OrderStatus.SHIPPED
    assert order.tracking_number == "TRACK123"


def test_delivered_order_cannot_be_cancelled():
    # Given
    order = make_order(status=OrderStatus.DELIVERED)

    # When
    with pytest.raises(InvalidStatusTransitionError):
        order.cancel()

    # Then
    assert order.status == OrderStatus.DELIVERED


def test_new_order_cannot_be_invoiced():
    # Given
    order = make_order(status=OrderStatus.NEW)

    # When
    can_be_invoiced = order.can_be_invoiced

    # Then
    assert can_be_invoiced is False
