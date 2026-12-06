from datetime import date

import pytest

from app.domain.invoice import format_invoice_number


def test_invoice_number_contains_year_month_and_padded_sequence():
    # Given
    issue_date = date(2026, 3, 9)

    # When
    number = format_invoice_number(issue_date, sequence=7)

    # Then
    assert number == "FV/2026/03/007"


def test_invoice_sequence_must_be_positive():
    # Given
    issue_date = date(2026, 3, 9)

    # When
    with pytest.raises(ValueError) as error:
        format_invoice_number(issue_date, sequence=0)

    # Then
    assert "positive" in str(error.value)
