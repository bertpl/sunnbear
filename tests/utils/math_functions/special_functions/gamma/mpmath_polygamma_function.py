"""This module computes the polygamma function in mpmath for the tests, much faster than mpmath's `psi` does next to a
pole."""

import mpmath


def mpmath_polygamma_function(n: int, x: mpmath.mpf) -> mpmath.mpf:
    """Return ``psi^(n)(x)``, for an order ``n`` of at least 1 and an ``x`` that is no pole, at mpmath's precision.

    The recurrence (DLMF 5.15.5) moves ``x`` to at least 1, where the function is ``(-1)^(n + 1)*n!*zeta(n + 1, x)``,
    with the Hurwitz zeta function (DLMF 25.11.12).
    """
    total = mpmath.mpf(0)
    while x < 1:
        total += 1 / x ** (n + 1)
        x += 1
    return (-1) ** (n + 1) * mpmath.factorial(n) * (total + mpmath.zeta(n + 1, x))
