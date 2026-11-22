import calendar
from itertools import combinations, product

import pytest
from allpairspy import AllPairs

from app.date_converter import convert_date


# The model is fixed-width strings. Impossible calendar dates are included
# to exercise rejection, so there are no excluded pairs.
parameters = {
    "year": ["2024", "2025", "1900", "2000"],
    "month": ["02", "04", "12"],
    "day": ["28", "29", "30", "31"],
}
test_cases = list(AllPairs(list(parameters.values())))


def test_selected_parameter_pairs_are_covered():
    for (left, left_name), (right, right_name) in combinations(enumerate(parameters), 2):
        expected = set(product(parameters[left_name], parameters[right_name]))
        observed = {(case[left], case[right]) for case in test_cases}
        assert observed == expected, f"Pairwise coverage for {left_name} and {right_name}"


@pytest.mark.parametrize("year,month,day", test_cases)
def test_date_pairwise(year, month, day):
    source = f"{year}-{month}-{day}"
    last_day = calendar.monthrange(int(year), int(month))[1]

    if int(day) <= last_day:
        assert convert_date(source) == f"{day}/{month}/{year}"
    else:
        with pytest.raises(ValueError, match="^Invalid calendar date$"):
            convert_date(source)
