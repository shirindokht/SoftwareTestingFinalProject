"""Category-partition frames for the source-based solver.

Leading coefficient: zero, positive, or negative.
Middle coefficient: zero, positive, or negative.
Constant coefficient: zero, positive, or negative.
Discriminant: positive, zero, negative, or nonfinite.
Precision: resolvable, unchanged from b squared, or root outside float range.

Constraints: a == 0 ends validation before discriminant classification.
For a != 0, c == 0 triggers the unchanged-discriminant guard. Classify
roots by discriminant sign only after the discriminant passes that guard.
"""

import pytest

from app.quadratic import NotEnoughPrecisionError, solve_quadratic


@pytest.mark.parametrize(
    "a,b,c,expected",
    [
        pytest.param(1, -5, 6, (3, 2), id="positive-D-negative-b"),
        pytest.param(1, 5, 6, (-3, -2), id="positive-D-positive-b"),
        pytest.param(-1, 0, 4, (-2, 2), id="positive-D-negative-a-zero-b"),
        pytest.param(1, 2, 1, (-1,), id="zero-D-positive-b"),
        pytest.param(-1, 2, -1, (1,), id="zero-D-negative-a"),
        pytest.param(1, 0, 1, (1j, -1j), id="negative-D-zero-b"),
        pytest.param(-2, 4, -4, (1 - 1j, 1 + 1j), id="negative-D-negative-a"),
        pytest.param(
            1, 2, 1 - 2**-30, (-1 - 2**-15, -1 + 2**-15), id="just-above-zero-D"
        ),
        pytest.param(
            1, 2, 1 + 2**-30, (-1 + (2**-15) * 1j, -1 - (2**-15) * 1j),
            id="just-below-zero-D",
        ),
    ],
)
def test_quadratic_root_categories(a, b, c, expected):
    assert solve_quadratic(a, b, c) == pytest.approx(expected, rel=1e-10, abs=1e-12)


@pytest.mark.parametrize(
    "a,b,c",
    [
        pytest.param(0, 2, -4, id="linear"),
        pytest.param(-0.0, 0, 5, id="nonzero-constant"),
        pytest.param(0, 0, 0, id="zero-polynomial"),
    ],
)
def test_zero_leading_coefficient_categories(a, b, c):
    with pytest.raises(ValueError, match="^a cannot be zero$"):
        solve_quadratic(a, b, c)


@pytest.mark.parametrize(
    "a,b,c,message",
    [
        pytest.param(1, 0, 0, "Insufficient numerical precision", id="zero-constant"),
        pytest.param(1, 1e16, 1, "Insufficient numerical precision", id="term-lost-to-rounding"),
        pytest.param(1, 1e200, 1, "Insufficient numerical precision", id="positive-D-overflow"),
        pytest.param(1e200, 0, 1e200, "Insufficient numerical precision", id="negative-D-overflow"),
        pytest.param(1e200, 1e200, 1e200, "Insufficient numerical precision", id="indeterminate-D"),
        pytest.param(1e-310, 1, -1e308, "Root exceeds floating-point range", id="real-root-overflow"),
        pytest.param(1e-323, 0, 1e308, "Root exceeds floating-point range", id="complex-root-overflow"),
    ],
)
def test_precision_categories(a, b, c, message):
    with pytest.raises(NotEnoughPrecisionError, match=message):
        solve_quadratic(a, b, c)
