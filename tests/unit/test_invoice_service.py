from datetime import date, datetime
from decimal import Decimal

import pytest

from app.domain.errors import InvoiceAlreadyIssuedError
from app.domain.invoice import Invoice
from app.domain.order import OrderStatus
from app.services.invoice_service import InvoiceService
from tests.builders import make_order
from tests.fakes import FixedClock, InMemoryInvoiceRepository, InMemoryOrderRepository

NOVEMBER_DAY = datetime(2026, 11, 15, 12, 0)


def test_invoice_numbers_are_consecutive_within_month():
    # Given
    orders = InMemoryOrderRepository()
    first = orders.add(make_order(status=OrderStatus.PAID))
    second = orders.add(make_order(status=OrderStatus.PAID))
    service = InvoiceService(InMemoryInvoiceRepository(), orders, FixedClock(NOVEMBER_DAY))

    # When
    first_invoice = service.issue_for_order(first.id)
    second_invoice = service.issue_for_order(second.id)

    # Then
    assert first_invoice.number == "FV/2026/11/001"
    assert second_invoice.number == "FV/2026/11/002"


def test_invoice_numbering_restarts_in_new_month():
    # Given
    orders = InMemoryOrderRepository()
    order = orders.add(make_order(status=OrderStatus.PAID))
    invoices = InMemoryInvoiceRepository()
    invoices.add(
        Invoice(
            number="FV/2026/10/001",
            order_id=999,
            issue_date=date(2026, 10, 31),
            total_net=Decimal("10.00"),
            total_vat=Decimal("2.30"),
            total_gross=Decimal("12.30"),
        )
    )
    service = InvoiceService(invoices, orders, FixedClock(NOVEMBER_DAY))

    # When
    invoice = service.issue_for_order(order.id)

    # Then
    assert invoice.number == "FV/2026/11/001"


def test_second_invoice_for_same_order_is_rejected():
    # Given
    orders = InMemoryOrderRepository()
    order = orders.add(make_order(status=OrderStatus.PAID))
    invoices = InMemoryInvoiceRepository()
    service = InvoiceService(invoices, orders, FixedClock(NOVEMBER_DAY))
    service.issue_for_order(order.id)

    # When
    with pytest.raises(InvoiceAlreadyIssuedError):
        service.issue_for_order(order.id)

    # Then
    assert len(invoices.list_all()) == 1
