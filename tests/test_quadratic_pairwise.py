import cmath
from itertools import combinations, product

import pytest
from allpairspy import AllPairs

from app.quadratic import (
    solve_quadratic,
    NotEnoughPrecisionError
)

parameters = [
    [0, 1, -1],    # a
    [0, 2, -2],    # b
    [0, 3, -3]     # c
]

test_cases = list(AllPairs(parameters))


def test_selected_parameter_pairs_are_covered():
    names = ("a", "b", "c")
    for left, right in combinations(range(len(parameters)), 2):
        expected = set(product(parameters[left], parameters[right]))
        observed = {(case[left], case[right]) for case in test_cases}
        assert observed == expected, f"Coverage for {names[left]} and {names[right]}"


@pytest.mark.parametrize("a,b,c", test_cases)
def test_quadratic_pairwise(a, b, c):

    if a == 0:
        with pytest.raises(ValueError, match="a cannot be zero"):
            solve_quadratic(a, b, c)
        return

    # Known limitation inherited from the Java solver
    if c == 0:
        with pytest.raises(NotEnoughPrecisionError):
            solve_quadratic(a, b, c)
        return

    discriminant = b**2 - 4*a*c

    if discriminant == 0:
        expected = (-b / (2*a),)
    else:
        expected = (
            (-b + cmath.sqrt(discriminant)) / (2*a),
            (-b - cmath.sqrt(discriminant)) / (2*a)
        )

    result = solve_quadratic(a, b, c)

    assert (
        result == pytest.approx(expected)
        or result == pytest.approx(expected[::-1])
    )
