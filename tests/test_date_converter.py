import pytest
from src.date_converter import convert_date


def test_valid_date():
    result = convert_date("2026-10-10")
    assert result == "10/10/2026"


def test_leap_year():
    result = convert_date("2024-02-29")
    assert result == "29/02/2024"


def test_invalid_date():
    with pytest.raises(ValueError):
        convert_date("2026-02-30")