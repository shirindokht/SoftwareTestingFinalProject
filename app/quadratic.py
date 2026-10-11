import cmath

def solve_quadratic(a, b, c):
    if a == 0:
        if b == 0:
            if c == 0:
                return None
            return ()
        return (-c / b,)

    delta = b**2 - 4*a*c

    root1 = (-b + cmath.sqrt(delta)) / (2*a)
    root2 = (-b - cmath.sqrt(delta)) / (2*a)

    return (root1, root2)