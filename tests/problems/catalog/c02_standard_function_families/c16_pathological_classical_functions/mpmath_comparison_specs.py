"""This module holds the data for comparing the log-periodic oscillation with mpmath."""

import mpmath

from tests.problems.helpers.mpmath_comparison import MpmathComparisonSpec


def log_periodic_oscillation_in_mpmath(x, c, alpha, beta):
    """Return the real part of the complex power ``abs(u)^(alpha + i*beta)`` with the sign of ``u = x - c``."""
    with mpmath.workdps(50):
        u = mpmath.mpf(x) - mpmath.mpf(c)
        if u == 0:
            return mpmath.mpf(0)
        else:
            return mpmath.sign(u) * mpmath.re(mpmath.power(abs(u), mpmath.mpc(alpha, beta)))


MPMATH_COMPARISON_SPECS = (
    MpmathComparisonSpec(
        formula_number=(2, 16, 8),
        mpmath_function=log_periodic_oscillation_in_mpmath,
        # the function oscillates at every scale around x = c, so the distances from c differ by orders of magnitude
        x_values_at_each_c=lambda _problem, c: tuple(c + u for u in (-0.3, 1e-8, 1e-3, 0.123, 0.5, 0.9)),
    ),
)
