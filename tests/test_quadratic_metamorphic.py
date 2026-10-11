import pytest
from src.quadratic import solve_quadratic


@pytest.mark.parametrize(
    "a,b,c",
    [
        (1, -5, 6),   # Two real roots
        (1, 2, 1),    # Repeated root
        (1, 0, 1),    # Complex roots
        (0, 2, -4),   # Linear equation
        (0, 0, 5),    # No solution
        (0, 0, 0),    # Infinite solutions
    ],
)
@pytest.mark.parametrize("factor", [2, -2])
def test_scaling_metamorphic_relation(a, b, c, factor):

    # Original result
    original = solve_quadratic(a, b, c)

    # Multiply all coefficients by the same nonzero factor
    transformed = solve_quadratic(
        a * factor,
        b * factor,
        c * factor
    )

    # The solution must remain unchanged
    if original is None:
        assert transformed is None
    else:
        assert len(transformed) == len(original)

        assert (
            transformed == pytest.approx(original)
            or transformed == pytest.approx(original[::-1])
        )