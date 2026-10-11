import pytest
from src.quadratic import solve_quadratic


@pytest.mark.parametrize(
    "a,b,c,expected",
    [
        (1, -5, 6, (3, 2)),       # Two real roots
        (1, 2, 1, (-1, -1)),     # Repeated root
        (1, 0, 1, (1j, -1j)),    # Complex roots
        (-1, 0, 4, (-2, 2)),     # Negative a
        (0, 2, -4, (2,)),        # Linear equation
        (0, 0, 5, ()),           # No solution
        (0, 0, 0, None),         # Infinite solutions
    ],
)
def test_quadratic_categories(a, b, c, expected):
    result = solve_quadratic(a, b, c)
    assert result == expected