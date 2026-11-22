import pytest

from app.quadratic import solve_quadratic


# Both source and follow-up equations have nonzero a and c, moderate
# coefficients, and a discriminant that survives the source precision guard.
# The repeated-root case uses exactly representable coefficients.
@pytest.fixture(params=[
    pytest.param((1, -5, 6), id="distinct-real"),
    pytest.param((1, 2, 1), id="repeated-real"),
    pytest.param((1, 2, 5), id="complex"),
    pytest.param((-1, 0, 4), id="zero-middle-coefficient"),
])
def coefficients(request):
    return request.param


def assert_roots_match(actual, expected):
    assert (
        actual == pytest.approx(expected, rel=1e-8, abs=1e-10)
        or actual == pytest.approx(expected[::-1], rel=1e-8, abs=1e-10)
    )


@pytest.mark.parametrize("factor", [0.5, 2, -2])
def test_coefficient_scaling_preserves_roots(coefficients, factor):
    # Multiplication of the polynomial by a nonzero factor preserves its zeros.
    original = solve_quadratic(*coefficients)
    scaled = solve_quadratic(*(factor * value for value in coefficients))
    assert_roots_match(scaled, original)


def test_variable_reflection_negates_roots(coefficients):
    # Substitution x -> -x negates the middle coefficient and every root.
    a, b, c = coefficients
    original = solve_quadratic(a, b, c)
    reflected = solve_quadratic(a, -b, c)
    assert_roots_match(reflected, tuple(-root for root in original))


def test_reversing_coefficients_reciprocates_roots(coefficients):
    # x² p(1/x) reverses coefficients. Nonzero c keeps the new leading
    # coefficient nonzero and ensures the original roots have reciprocals.
    a, b, c = coefficients
    original = solve_quadratic(a, b, c)
    reversed_roots = solve_quadratic(c, b, a)
    assert_roots_match(reversed_roots, tuple(1 / root for root in original))
