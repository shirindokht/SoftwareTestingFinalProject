import pytest
from src.date_converter import convert_date


@pytest.mark.parametrize(
    "date_string, expected",
    [
        # Valid dates
        ("2026-10-10", "10/10/2026"),
        ("2026-01-01", "01/01/2026"),
        ("2026-12-31", "31/12/2026"),

        # Leap years
        ("2024-02-29", "29/02/2024"),
        ("2000-02-29", "29/02/2000"),
        ("1900-02-29", None),

        # Invalid dates
        ("2025-02-29", None),
        ("2026-04-31", None),
        ("2026-01-00", None),
        ("2026-13-10", None),

        # Invalid input formats
        ("10/10/2026", None),
        (20261010, None),
    ],
)
def test_date_categories(date_string, expected):
    if expected is None:
        with pytest.raises(ValueError):
            convert_date(date_string)
    else:
        assert convert_date(date_string) == expected