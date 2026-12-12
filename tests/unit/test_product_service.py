import pytest

from app.domain.errors import ProductNotFoundError
from app.services.product_service import ProductService
from tests.builders import make_product
from tests.fakes import InMemoryProductRepository


def test_updating_missing_product_is_rejected():
    # Given
    service = ProductService(InMemoryProductRepository())
    product = make_product()
    product.id = 42

    # When
    with pytest.raises(ProductNotFoundError) as error:
        service.update_product(product)

    # Then
    assert "42" in str(error.value)


def test_listing_active_products_skips_withdrawn_ones():
    # Given
    service = ProductService(InMemoryProductRepository())
    service.add_product(make_product(name="Mysz"))
    service.add_product(make_product(name="Stary model", active=False))

    # When
    products = service.list_products(active_only=True)

    # Then
    assert [product.name for product in products] == ["Mysz"]
