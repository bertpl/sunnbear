"""This module holds the data for comparing the triangle wave, at ``c = 0``, and the smoothstep with mpmath."""

import mpmath

from tests.problems.helpers.mpmath_comparison import MpmathComparisonSpec, x_values_at_fractions_from_a_to_b


def triangle_wave_in_mpmath(x, _c, d, _b):
    """Return ``(2/pi)*asin(cos(pi*x)) - d``, the formula at ``c = 0``.

    Its 1st term is another form of the triangle wave.
    """
    with mpmath.workdps(50):
        return 2 / mpmath.pi * mpmath.asin(mpmath.cos(mpmath.pi * mpmath.mpf(x))) - mpmath.mpf(d)


def smoothstep_in_mpmath(x, c, n, b, d):
    """Return ``I_t(n + 1, n + 1) - d`` with ``t = x - b*c + 1/2``, limited to the range from 0 to 1.

    ``I_t`` is the regularized incomplete beta function, which equals the generalized smoothstep ``S_n(t)`` of order
    ``n``.
    """
    with mpmath.workdps(50):
        t = mpmath.mpf(x) - mpmath.mpf(b) * mpmath.mpf(c) + mpmath.mpf(0.5)
        smoothstep = mpmath.betainc(n + 1, n + 1, 0, min(max(t, 0), 1), regularized=True)
        return smoothstep - mpmath.mpf(d)


def x_values_of_smoothstep(problem, c):
    """Return both bounds, and x-values on the step, which ``c`` moves by ``b*c``."""
    _, b, _ = problem.id.param_values
    offsets = (1e-6 - 0.5, -0.4, -0.25, -0.05, 0.0, 0.2, 0.45, 0.499)
    return problem.a, *(b * c + offset for offset in offsets), problem.b


MPMATH_COMPARISON_SPECS = (
    MpmathComparisonSpec(
        formula_number=(2, 12, 5),
        mpmath_function=triangle_wave_in_mpmath,
        x_values_at_each_c=x_values_at_fractions_from_a_to_b(0.0, 0.03, 0.41, 0.77, 1.0),
        is_compared_at_c_0_only=True,
    ),
    MpmathComparisonSpec(
        formula_number=(2, 12, 11),
        mpmath_function=smoothstep_in_mpmath,
        x_values_at_each_c=x_values_of_smoothstep,
    ),
)
