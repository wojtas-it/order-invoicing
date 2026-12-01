import pytest

from app.domain.errors import ValidationError
from tests.builders import make_customer


def test_customer_with_invalid_postal_code_is_rejected():
    # Given
    postal_code = "30001"

    # When
    with pytest.raises(ValidationError) as error:
        make_customer(postal_code=postal_code)

    # Then
    assert "Kod pocztowy" in str(error.value)


def test_customer_with_invalid_email_is_rejected():
    # Given
    email = "jan.kowalski.example.com"

    # When
    with pytest.raises(ValidationError) as error:
        make_customer(email=email)

    # Then
    assert "e-mail" in str(error.value)


def test_customer_tax_id_is_stored_without_dashes():
    # Given
    tax_id = "123-456-32-18"

    # When
    customer = make_customer(tax_id=tax_id)

    # Then
    assert customer.tax_id == "1234563218"
    assert customer.is_company
