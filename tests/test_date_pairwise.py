import calendar
import pytest
from allpairspy import AllPairs
from app.date_converter import convert_date

# Different years, months, and days
parameters = [
    ["2024", "2025", "1900", "2000"],
    ["02", "04", "12"],
    ["28", "29", "30", "31"]
]

# Generate pairwise combinations
test_cases = list(AllPairs(parameters))


@pytest.mark.parametrize("year,month,day", test_cases)
def test_date_pairwise(year, month, day):
    input_date = f"{year}-{month}-{day}"

    # Check whether the date is valid
    max_day = calendar.monthrange(
        int(year), int(month)
    )[1]

    if int(day) <= max_day:
        expected = f"{day}/{month}/{year}"
        assert convert_date(input_date) == expected
    else:
        with pytest.raises(ValueError):
            convert_date(input_date)