"""This module holds the data for comparing the parabolic cylinder functions with mpmath."""

import mpmath

from tests.problems.helpers.mpmath_comparison import MpmathComparisonSpec, x_values_at_fractions_from_a_to_b

# mpmath adds the order to numbers near 1, so it needs more than 151 digits to keep an order of 2^-500.
MPMATH_DIGITS = 200


def parabolic_cylinder_function_d_in_mpmath(x, c, nu, d, *_):
    """Return ``D_nu(x - c) - d``."""
    with mpmath.workdps(MPMATH_DIGITS):
        return mpmath.pcfd(nu, mpmath.mpf(x) - c) - d


def parabolic_cylinder_function_v_in_mpmath(x, c, alpha, *_):
    """Return ``V(alpha, x - c)``.

    At ``x = c``, this is the closed form of ``V(alpha, 0)`` (DLMF 12.2.8), because mpmath's ``pcfv`` raises an error
    where that value is exactly 0, such as at ``alpha = -4.5``.
    """
    with mpmath.workdps(MPMATH_DIGITS):
        if x == c:
            half_alpha = mpmath.mpf(alpha) / 2
            numerator = mpmath.pi * 2 ** (half_alpha + 0.25)
            return numerator * mpmath.rgamma(0.75 - half_alpha) ** 2 * mpmath.rgamma(0.25 + half_alpha)
        else:
            return mpmath.pcfv(alpha, mpmath.mpf(x) - c)


MPMATH_COMPARISON_SPECS = tuple(
    MpmathComparisonSpec(
        formula_number=formula_number,
        mpmath_function=mpmath_function,
        c_values=(0.0, 0.1),
        x_values_at_each_c=x_values_at_fractions_from_a_to_b(0.0, 0.003, 0.21, 0.5, 0.77, 0.999, 1.0),
        rel_tolerance=1e-13,
    )
    for formula_number, mpmath_function in (
        ((2, 7, 7, 1), parabolic_cylinder_function_d_in_mpmath),
        ((2, 7, 7, 2), parabolic_cylinder_function_v_in_mpmath),
    )
)
