import pytest
from app.date_converter import convert_date


def test_valid_date():
    result = convert_date("2026-10-10")
    assert result == "10/10/2026"


def test_leap_year():
    result = convert_date("2024-02-29")
    assert result == "29/02/2024"


def test_invalid_date():
    with pytest.raises(ValueError):
        convert_date("2026-02-30")

def test_non_string_error_message():
    with pytest.raises(ValueError, match="^Date must be a string$"):
        convert_date(20261010)

def test_invalid_format_error_message():
    with pytest.raises(ValueError, match="^Invalid date format$"):
        convert_date("10/10/2026")