from app.domain.tax_id import is_valid_nip


def test_nip_with_correct_checksum_is_valid():
    # Given
    nip = "1234563218"

    # When
    result = is_valid_nip(nip)

    # Then
    assert result is True


def test_nip_written_with_dashes_is_valid():
    # Given
    nip = "123-456-32-18"

    # When
    result = is_valid_nip(nip)

    # Then
    assert result is True


def test_nip_with_wrong_checksum_is_invalid():
    # Given
    nip = "1234563219"

    # When
    result = is_valid_nip(nip)

    # Then
    assert result is False


def test_nip_with_wrong_length_is_invalid():
    # Given
    nip = "123456321"

    # When
    result = is_valid_nip(nip)

    # Then
    assert result is False


def test_nip_with_non_ascii_digit_is_invalid():
    # Given
    nip = "123456321²"

    # When
    result = is_valid_nip(nip)

    # Then
    assert result is False
