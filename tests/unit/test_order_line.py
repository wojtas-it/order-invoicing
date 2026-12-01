import pytest

from app.domain.errors import ValidationError
from app.domain.order_line import OrderLine, merge_order_lines


def test_lines_with_the_same_product_are_merged():
    # Given
    lines = [
        OrderLine(product_id=1, quantity=1),
        OrderLine(product_id=2, quantity=1),
        OrderLine(product_id=1, quantity=2),
    ]

    # When
    quantities = merge_order_lines(lines)

    # Then
    assert quantities == {1: 3, 2: 1}


def test_line_with_zero_quantity_is_rejected():
    # Given
    quantity = 0

    # When
    with pytest.raises(ValidationError) as error:
        OrderLine(product_id=1, quantity=quantity)

    # Then
    assert "Ilość" in str(error.value)
