import math


class NotEnoughPrecisionError(ValueError):
    pass


def sqrt_by_newton(value):
    if value == 0:
        return 0.0

    estimate = (1 + value) / 2

    while True:
        updated = (estimate + value / estimate) / 2

        if estimate - updated < 1e-8:
            return updated

        estimate = updated


def solve_quadratic(a, b, c):
    """Return numerical roots using the Java solver's Newton and mixed formulas."""
    a, b, c = float(a), float(b), float(c)

    if a == 0:
        raise ValueError("a cannot be zero")

    b_squared = b * b
    discriminant = b_squared - 4 * a * c

    # Preserve the source precision guard, including its rejection of c == 0.
    if not math.isfinite(discriminant) or discriminant == b_squared:
        raise NotEnoughPrecisionError("Insufficient numerical precision")

    if discriminant < 0:
        root = sqrt_by_newton(-discriminant)
        real = -b / (2 * a)
        imaginary = root / (2 * a)

        if not math.isfinite(real) or not math.isfinite(imaginary):
            raise NotEnoughPrecisionError("Root exceeds floating-point range")

        return (complex(real, imaginary), complex(real, -imaginary))

    root = sqrt_by_newton(discriminant)
    sign = 1 if b > 0 else -1

    q = -0.5 * (b + sign * root)

    x1 = q / a
    x2 = c / q

    if not math.isfinite(x1) or not math.isfinite(x2):
        raise NotEnoughPrecisionError("Root exceeds floating-point range")

    if x1 == x2:
        return (x1,)

    return (x1, x2)
