from src.quadratic import solve_quadratic


def test_two_real_roots():
    result = solve_quadratic(1, -5, 6)
    assert set(result) == {2, 3}


def test_linear_equation():
    result = solve_quadratic(0, 2, -4)
    assert result == (2,)