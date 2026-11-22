"""Category-partition choices and constraints for date conversion.

Input type: string or non-string.
Text shape: exact ASCII YYYY-MM-DD, wrong field order/separator, wrong
field width, extra text, empty text, or non-ASCII digits.
Year: zero, lower/upper supported boundary, common year, ordinary leap
year, century divisible by 400, or century not divisible by 400.
Month: zero, February, 30-day month, 31-day month, or above 12.
Day: zero, first, last valid, or above the selected month's last day.

Only strings enter the text-shape category. Calendar choices apply only
to exact-shape strings. A valid year and month are needed to interpret
the last-day choice. Invalid frames isolate one rejected choice where
possible so they exercise the intended validation stage.
"""

import pytest

from app.date_converter import convert_date


@pytest.mark.parametrize(
    "source, expected",
    [
        pytest.param("0001-01-01", "01/01/0001", id="minimum-year-first-day"),
        pytest.param("9999-12-31", "31/12/9999", id="maximum-year-last-day"),
        pytest.param("2026-01-31", "31/01/2026", id="31-day-month-end"),
        pytest.param("2026-04-30", "30/04/2026", id="30-day-month-end"),
        pytest.param("2025-02-28", "28/02/2025", id="common-february-end"),
        pytest.param("2024-02-29", "29/02/2024", id="ordinary-leap-day"),
        pytest.param("2000-02-29", "29/02/2000", id="century-leap-day"),
        pytest.param("1900-02-28", "28/02/1900", id="common-century-february-end"),
    ],
)
def test_valid_date_frames(source, expected):
    assert convert_date(source) == expected


@pytest.mark.parametrize(
    "source, message",
    [
        pytest.param(None, "Date must be a string", id="non-string"),
        pytest.param("", "Invalid date format", id="empty"),
        pytest.param("10-09-2026", "Invalid date format", id="wrong-order"),
        pytest.param("2026/09/10", "Invalid date format", id="wrong-separator"),
        pytest.param("2026-9-10", "Invalid date format", id="short-month"),
        pytest.param("2026-09-1", "Invalid date format", id="short-day"),
        pytest.param("10000-09-10", "Invalid date format", id="long-year"),
        pytest.param("2026-09-10\n", "Invalid date format", id="trailing-newline"),
        pytest.param("２０２４-02-29", "Invalid date format", id="unicode-digits"),
        pytest.param("0000-01-01", "Invalid calendar date", id="zero-year"),
        pytest.param("2026-00-10", "Invalid calendar date", id="zero-month"),
        pytest.param("2026-13-10", "Invalid calendar date", id="month-overflow"),
        pytest.param("2026-01-00", "Invalid calendar date", id="zero-day"),
        pytest.param("2026-01-32", "Invalid calendar date", id="31-day-month-overflow"),
        pytest.param("2026-04-31", "Invalid calendar date", id="30-day-month-overflow"),
        pytest.param("2025-02-29", "Invalid calendar date", id="common-year-no-leap-day"),
        pytest.param("1900-02-29", "Invalid calendar date", id="century-no-leap-day"),
        pytest.param("1500-02-29", "Invalid calendar date", id="pre-cutover-no-leap-day"),
        pytest.param("2024-02-30", "Invalid calendar date", id="leap-month-overflow"),
    ],
)
def test_rejected_date_frames(source, message):
    with pytest.raises(ValueError, match=f"^{message}$"):
        convert_date(source)
