import pytest

from app.date_converter import convert_date


@pytest.mark.parametrize(
    "source, expected",
    [
        ("2026-03-09", "09/03/2026"),
        ("2024-02-29", "29/02/2024"),
        ("1970-01-01", "01/01/1970"),
        ("0001-01-02", "02/01/0001"),
        ("1582-10-10", "10/10/1582"),
    ],
)
def test_valid_date(source, expected):
    assert convert_date(source) == expected


@pytest.mark.parametrize(
    "source, message",
    [
        ("2026-02-30", "Invalid calendar date"),
        ("1900-02-29", "Invalid calendar date"),
        ("2026-01-01junk", "Invalid date format"),
        ("10/10/2026", "Invalid date format"),
        (20261010, "Date must be a string"),
    ],
)
def test_date_error(source, message):
    with pytest.raises(ValueError, match=f"^{message}$"):
        convert_date(source)
