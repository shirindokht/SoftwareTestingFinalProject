import pytest

from app.quadratic import (
    solve_quadratic,
    NotEnoughPrecisionError
)


def test_two_real_roots():
    result = solve_quadratic(1, -5, 6)
    assert result == pytest.approx((3, 2))


def test_repeated_root():
    result = solve_quadratic(1, -4, 4)
    assert result == pytest.approx((2,))


def test_complex_roots():
    result = solve_quadratic(1, 0, 1)
    assert result == pytest.approx((1j, -1j))


def test_zero_leading_coefficient():
    with pytest.raises(ValueError, match="^a cannot be zero$"):
        solve_quadratic(0, 2, -4)


def test_source_precision_guard_rejects_zero_constant():
    with pytest.raises(NotEnoughPrecisionError):
        solve_quadratic(1, -5, 0)


@pytest.mark.xfail(
    strict=True,
    raises=NotEnoughPrecisionError,
    reason="Java's precision guard rejects solvable quadratics with c == 0",
)
@pytest.mark.parametrize("b,expected", [(-5, (5, 0)), (0, (0,))])
def test_zero_constant_mathematical_roots(b, expected):
    assert solve_quadratic(1, b, 0) == pytest.approx(expected)


@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="Java's absolute Newton stopping threshold loses relative accuracy",
)
def test_tiny_discriminant_mathematical_roots():
    result = solve_quadratic(1, 0, 1e-24)
    assert result == pytest.approx((1e-12j, -1e-12j), rel=1e-7, abs=1e-20)
