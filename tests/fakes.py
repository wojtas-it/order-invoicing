from dataclasses import replace
from datetime import datetime

from app.domain.invoice import Invoice
from app.domain.order import Order, OrderStatus
from app.domain.product import Product
from app.services.ports import ShipmentRequest


class FixedClock:
    def __init__(self, moment: datetime) -> None:
        self.moment = moment

    def now(self) -> datetime:
        return self.moment


class InMemoryProductRepository:
    def __init__(self) -> None:
        self._products: dict[int, Product] = {}

    def add(self, product: Product) -> Product:
        product.id = len(self._products) + 1
        self._products[product.id] = product
        return product

    def get(self, product_id: int) -> Product | None:
        return self._products.get(product_id)

    def list_all(self, active_only: bool = False) -> list[Product]:
        return [product for product in self._products.values() if product.active or not active_only]

    def update(self, product: Product) -> None:
        assert product.id is not None
        self._products[product.id] = product


class InMemoryOrderRepository:
    def __init__(self) -> None:
        self._orders: dict[int, Order] = {}

    def add(self, order: Order) -> Order:
        order.id = len(self._orders) + 1
        self._orders[order.id] = order
        return order

    def get(self, order_id: int) -> Order | None:
        return self._orders.get(order_id)

    def list_all(self, status: OrderStatus | None = None) -> list[Order]:
        return [order for order in self._orders.values() if status in (None, order.status)]

    def update(self, order: Order) -> None:
        assert order.id is not None
        self._orders[order.id] = order


class InMemoryInvoiceRepository:
    def __init__(self) -> None:
        self._invoices: list[Invoice] = []

    def add(self, invoice: Invoice) -> Invoice:
        stored = replace(invoice, id=len(self._invoices) + 1)
        self._invoices.append(stored)
        return stored

    def get(self, invoice_id: int) -> Invoice | None:
        return next((invoice for invoice in self._invoices if invoice.id == invoice_id), None)

    def find_by_order(self, order_id: int) -> Invoice | None:
        return next((invoice for invoice in self._invoices if invoice.order_id == order_id), None)

    def list_all(self) -> list[Invoice]:
        return list(self._invoices)

    def count_issued_in_month(self, year: int, month: int) -> int:
        return sum(
            1
            for invoice in self._invoices
            if (invoice.issue_date.year, invoice.issue_date.month) == (year, month)
        )


class RecordingCarrier:
    """Carrier stub that remembers shipment requests and can simulate a failure."""

    def __init__(self, tracking_number: str = "TRACK123", error: Exception | None = None) -> None:
        self.tracking_number = tracking_number
        self.error = error
        self.requests: list[ShipmentRequest] = []

    def create_shipment(self, request: ShipmentRequest) -> str:
        self.requests.append(request)
        if self.error is not None:
            raise self.error
        return self.tracking_number
