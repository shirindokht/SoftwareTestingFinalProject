import pytest
from app.date_converter import convert_date


@pytest.mark.parametrize(
    "original_date,new_year",
    [
        ("2026-10-10", "2027"),
        ("2026-01-01", "2028"),
        ("2024-02-29", "2028"),
        ("2000-02-29", "2004"),
        ("2025-12-31", "2026"),
        ("1900-02-28", "1901"),
    ],
)
def test_year_change_metamorphic_relation(original_date, new_year):

    # Convert original date
    original_result = convert_date(original_date)

    # Change only the year
    modified_date = new_year + original_date[4:]
    modified_result = convert_date(modified_date)

    # Day and month must remain unchanged
    assert modified_result[:6] == original_result[:6]

    # Year must match the new year
    assert modified_result[6:] == new_year