"""Regression checks kept separate from the three technique suites."""

from decimal import Decimal, localcontext
import math

import pytest

from app.quadratic import NotEnoughPrecisionError, solve_quadratic


@pytest.mark.parametrize(
    "b",
    [
        pytest.param(0.5, id="fractional-b"),
        pytest.param(1.0, id="b-equals-one"),
        pytest.param(math.nextafter(1.0, math.inf), id="b-just-above-one"),
    ],
)
def test_separated_real_roots_retain_relative_accuracy(b):
    # The discriminant is still distinguishable from b², but direct
    # subtraction in binary64 can lose many significant bits of the small root.
    a, c = 2.0, b * b * 3 * 2**-57
    with localcontext() as context:
        context.prec = 70
        da, db, dc = map(Decimal, (a, b, c))
        root = (db * db - 4 * da * dc).sqrt()
        expected = sorted(float((-db + sign * root) / (2 * da)) for sign in (-1, 1))

    actual = sorted(solve_quadratic(a, b, c))
    assert actual == pytest.approx(expected, rel=1e-12, abs=0)


def test_non_unit_quadratic_with_irrational_complex_roots():
    # Completing the square gives (x - 1/4)² = -7/16.
    expected = (0.25 - math.sqrt(7) / 4 * 1j, 0.25 + math.sqrt(7) / 4 * 1j)
    actual = sorted(solve_quadratic(2, -1, 1), key=lambda root: root.imag)
    assert actual == pytest.approx(expected, rel=1e-12, abs=0)


@pytest.mark.parametrize(
    "coefficients, message",
    [
        pytest.param((2, 1e16, 1), "Insufficient numerical precision", id="lost-discriminant-term"),
        pytest.param((1e-310, 1, -1e308), "Root exceeds floating-point range", id="real-overflow"),
        pytest.param((1e-323, 0, 1e308), "Root exceeds floating-point range", id="complex-overflow"),
    ],
)
def test_precision_error_reports_exact_message(coefficients, message):
    with pytest.raises(NotEnoughPrecisionError) as failure:
        solve_quadratic(*coefficients)
    assert str(failure.value) == message
