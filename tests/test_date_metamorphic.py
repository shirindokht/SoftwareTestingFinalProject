from datetime import date, timedelta

import pytest

from app.date_converter import convert_date


def output_date(source):
    day, month, year = map(int, convert_date(source).split("/"))
    return date(year, month, day)


@pytest.mark.parametrize(
    "source, offset",
    [
        pytest.param(date(2026, 3, 9), 1, id="within-month"),
        pytest.param(date(2026, 4, 30), 1, id="month-rollover"),
        pytest.param(date(2025, 12, 31), 1, id="year-rollover"),
        pytest.param(date(2024, 2, 28), 1, id="into-leap-day"),
        pytest.param(date(2000, 2, 29), 1, id="out-of-leap-day"),
        pytest.param(date(1900, 3, 1), -1, id="back-across-common-century-february"),
    ],
)
def test_day_shift_preserves_calendar_distance(source, offset):
    # The shifted date must stay within years 1 through 9999.
    follow_up = source + timedelta(days=offset)
    original_result = output_date(source.isoformat())
    follow_up_result = output_date(follow_up.isoformat())
    assert follow_up_result - original_result == timedelta(days=offset)


@pytest.mark.parametrize(
    "source",
    [
        pytest.param("0001-01-02", id="low-year"),
        pytest.param("1600-02-29", id="century-leap-day"),
        pytest.param("1900-02-28", id="common-century"),
        pytest.param("2026-12-31", id="year-end"),
    ],
)
def test_gregorian_cycle_preserves_day_and_month(source):
    # The Gregorian leap-year pattern repeats every 400 years. Both years
    # must fit the four-digit supported range.
    next_year = int(source[:4]) + 400
    follow_up = f"{next_year:04d}{source[4:]}"
    original_result = convert_date(source)
    assert convert_date(follow_up) == f"{original_result[:6]}{next_year:04d}"


@pytest.mark.parametrize(
    "source, new_month",
    [
        pytest.param("2026-01-15", "12", id="january-to-december"),
        pytest.param("2024-02-29", "03", id="leap-february-to-march"),
        pytest.param("1900-02-28", "04", id="february-to-april"),
    ],
)
def test_month_replacement_preserves_day_and_year(source, new_month):
    follow_up = f"{source[:5]}{new_month}{source[7:]}"

    original_result = convert_date(source)
    follow_up_result = convert_date(follow_up)

    expected = f"{original_result[:3]}{new_month}{original_result[5:]}"

    assert follow_up_result == expected