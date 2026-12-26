"""This module computes in mpmath, for tests, Hadamard's gamma function, which mpmath lacks."""

import mpmath


def mpmath_hadamards_gamma_function(x: mpmath.mpf) -> mpmath.mpf:
    """Return Hadamard's gamma function by its definition, with a relative error of about 10^-39.

    The definition has no value at an integer of at most 0, where ``Gamma`` has a pole, so the function evaluates it at
    ``x + 10^-40``. It uses 200 digits, because the definition subtracts nearly equal values next to a pole.
    """
    with mpmath.workdps(200):
        x = x + mpmath.mpf(10) ** -40
        digamma_difference = mpmath.digamma(x / 2) - mpmath.digamma((x + 1) / 2)
        return mpmath.gamma(x) * (1 + mpmath.sin(mpmath.pi * x) / (2 * mpmath.pi) * digamma_difference)
