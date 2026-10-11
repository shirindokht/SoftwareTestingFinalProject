import pytest
from allpairspy import AllPairs
from app.quadratic import solve_quadratic

# Possible values for each input
parameters = [
    [0, 1, -1],   # a
    [0, 2, -2],   # b
    [0, 3, -3]    # c
]

# Automatically generate pairwise combinations
test_cases = list(AllPairs(parameters))


@pytest.mark.parametrize("a,b,c", test_cases)
def test_quadratic_pairwise(a, b, c):
    result = solve_quadratic(a, b, c)

    if a == 0 and b == 0:
        assert result is None if c == 0 else result == ()

    elif a == 0:
        assert result == (-c / b,)

    else:
        assert len(result) == 2

        for root in result:
            assert abs(a * root**2 + b * root + c) < 1e-8